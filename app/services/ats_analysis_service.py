"""Deterministic ATS compatibility analysis service.

Scoring is entirely rule-based and reproducible.  The LLM is used *only* for
generating human-readable narrative (strengths, weaknesses, suggestions).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.client import LLMRequestError, request_json_completion
from app.ai.prompts.ats_analysis import SYSTEM_PROMPT, build_ats_narrative_prompt
from app.core.config import get_settings
from app.models.ats_analysis import ATSAnalysis
from app.models.candidate_profile import CandidateProfile
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.schemas.ats_analysis import ATSNarrative
from app.schemas.job_analysis import JDAnalysisExtraction


# ---------------------------------------------------------------------------
# Error types
# ---------------------------------------------------------------------------

class CandidateNotFoundError(ValueError):
    """Raised when the requested candidate profile does not exist."""


class JobNotFoundError(ValueError):
    """Raised when the requested job does not exist."""


class JobAnalysisNotFoundError(ValueError):
    """Raised when the requested job has no analysis yet."""


class ATSAnalysisNotFoundError(ValueError):
    """Raised when the requested ATS analysis does not exist."""


class ATSAnalysisError(ValueError):
    """Raised when ATS analysis cannot be completed."""


# ---------------------------------------------------------------------------
# Scoring weights (must sum to 1.0)
# ---------------------------------------------------------------------------

WEIGHT_SKILL = 0.40
WEIGHT_KEYWORD = 0.25
WEIGHT_EXPERIENCE = 0.20
WEIGHT_EDUCATION = 0.15


# ---------------------------------------------------------------------------
# Internal scoring result container
# ---------------------------------------------------------------------------

@dataclass
class _DeterministicResult:
    """All deterministic outputs computed before any LLM call."""

    skill_match: int = 0
    keyword_match: int = 0
    experience_match: int = 0
    education_match: int = 0
    overall_score: int = 0
    matching_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    missing_technologies: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Normalisation helpers
# ---------------------------------------------------------------------------

_CLEAN_RE = re.compile(r"[^a-z0-9#+.\s]")


def _normalise(text: str) -> str:
    """Lowercase, strip special chars except #, +, ., collapse whitespace."""
    return _CLEAN_RE.sub("", text.lower()).strip()


def _normalise_set(items: list[str]) -> set[str]:
    """Return a set of normalised, non-empty strings."""
    return {n for raw in items if (n := _normalise(raw))}


# ---------------------------------------------------------------------------
# Deterministic scoring functions
# ---------------------------------------------------------------------------

def _compute_skill_match(
    candidate_skills: set[str],
    required_skills: set[str],
    preferred_skills: set[str],
) -> tuple[int, list[str], list[str]]:
    """Return (score 0-100, matching_skills, missing_skills).

    Required skills carry full weight, preferred skills carry half weight.
    """
    if not required_skills and not preferred_skills:
        return 100, sorted(candidate_skills), []

    # All skills the job asks for (combined)
    all_job_skills = required_skills | preferred_skills

    matching_normalised = candidate_skills & all_job_skills
    missing_normalised = all_job_skills - candidate_skills

    # Weighted scoring: required match is worth 2x preferred match
    required_matched = len(candidate_skills & required_skills)
    preferred_matched = len(candidate_skills & preferred_skills)

    total_required = len(required_skills)
    total_preferred = len(preferred_skills)

    # Weighted denominator: required counts double
    denominator = (total_required * 2) + total_preferred
    if denominator == 0:
        return 100, sorted(matching_normalised), sorted(missing_normalised)

    numerator = (required_matched * 2) + preferred_matched
    score = int(round((numerator / denominator) * 100))

    return min(score, 100), sorted(matching_normalised), sorted(missing_normalised)


def _compute_keyword_match(
    candidate_text: str,
    job_keywords: set[str],
    job_technologies: set[str],
) -> tuple[int, list[str]]:
    """Return (score 0-100, missing_technologies).

    Checks which job keywords and technologies appear in the candidate's
    raw resume text and skill list.
    """
    all_keywords = job_keywords | job_technologies
    if not all_keywords:
        return 100, []

    candidate_lower = candidate_text.lower()
    found = 0
    missing_techs: list[str] = []

    for kw in all_keywords:
        if kw in candidate_lower:
            found += 1
        elif kw in job_technologies:
            missing_techs.append(kw)

    score = int(round((found / len(all_keywords)) * 100))
    return min(score, 100), sorted(missing_techs)


def _parse_years(text: str) -> float | None:
    """Extract a numeric year value from strings like '3+ years', '2-4 years'."""
    # Range pattern: "2-4 years"
    range_match = re.search(r"(\d+)\s*[-–]\s*(\d+)\s*year", text, re.IGNORECASE)
    if range_match:
        return (float(range_match.group(1)) + float(range_match.group(2))) / 2

    # Single value: "3+ years", "3 years"
    single_match = re.search(r"(\d+)\+?\s*year", text, re.IGNORECASE)
    if single_match:
        return float(single_match.group(1))

    return None


def _compute_experience_match(
    candidate_experience: list[str],
    required_experience: str | None,
) -> int:
    """Return score 0-100 based on years of experience comparison.

    Heuristic: counts the number of distinct experience entries the candidate
    has and estimates total years.  Compares against the job's required years.
    """
    if not required_experience:
        return 100

    required_years = _parse_years(required_experience)
    if required_years is None:
        # Cannot parse requirement — give partial credit for having experience
        return 75 if candidate_experience else 25

    # Estimate candidate years from experience entries
    # Each entry is roughly 1-2 years of experience
    candidate_years = 0.0

    for entry in candidate_experience:
        entry_years = _parse_years(entry)
        if entry_years is not None:
            candidate_years += entry_years
        else:
            # Heuristic: each listed position ≈ 1.5 years
            candidate_years += 1.5

    if candidate_years >= required_years:
        return 100
    elif required_years > 0:
        ratio = candidate_years / required_years
        return min(int(round(ratio * 100)), 100)
    return 100


def _compute_education_match(
    candidate_education: list[str],
    required_education: str | None,
) -> int:
    """Return score 0-100 for education requirement satisfaction.

    Simple keyword-level matching against common degree levels.
    """
    if not required_education:
        return 100

    req_lower = required_education.lower()
    cand_text = " ".join(candidate_education).lower()

    if not candidate_education:
        return 0

    # Define degree hierarchy (higher index = higher degree)
    degree_levels = [
        (["high school", "diploma", "ged"], 1),
        (["associate", "associate's"], 2),
        (["bachelor", "bachelor's", "b.sc", "b.tech", "b.e", "b.s.", "b.a.", "bsc", "btech", "undergraduate"], 3),
        (["master", "master's", "m.sc", "m.tech", "m.s.", "m.a.", "msc", "mtech", "mba", "graduate degree"], 4),
        (["phd", "ph.d", "doctorate", "doctoral"], 5),
    ]

    def _get_level(text: str) -> int:
        for keywords, level in degree_levels:
            if any(kw in text for kw in keywords):
                return level
        return 0

    required_level = _get_level(req_lower)
    candidate_level = _get_level(cand_text)

    if required_level == 0:
        # Requirement exists but is not a standard degree — partial credit
        return 75 if candidate_education else 25

    if candidate_level >= required_level:
        return 100
    elif candidate_level > 0:
        return int(round((candidate_level / required_level) * 80))
    return 25  # Has education entries but no recognised degree


def _compute_deterministic(
    profile: CandidateProfile,
    extraction: JDAnalysisExtraction,
) -> _DeterministicResult:
    """Run all deterministic comparisons and return a composite result."""

    candidate_skills = _normalise_set(profile.skills)
    required_skills = _normalise_set(extraction.required_skills)
    preferred_skills = _normalise_set(extraction.preferred_skills)
    job_keywords = _normalise_set(extraction.keywords)
    job_technologies = _normalise_set(extraction.technologies)

    # Build full candidate text for keyword search
    candidate_text_parts = [
        " ".join(profile.skills),
        " ".join(profile.experience),
        " ".join(profile.education),
        " ".join(profile.projects),
        " ".join(profile.certifications),
        profile.raw_resume_text or "",
    ]
    candidate_text = " ".join(candidate_text_parts)

    skill_score, matching, missing = _compute_skill_match(
        candidate_skills, required_skills, preferred_skills,
    )
    keyword_score, missing_tech = _compute_keyword_match(
        candidate_text, job_keywords, job_technologies,
    )
    experience_score = _compute_experience_match(
        profile.experience, extraction.experience_required,
    )
    education_score = _compute_education_match(
        profile.education, extraction.education_required,
    )

    overall = int(round(
        (skill_score * WEIGHT_SKILL)
        + (keyword_score * WEIGHT_KEYWORD)
        + (experience_score * WEIGHT_EXPERIENCE)
        + (education_score * WEIGHT_EDUCATION)
    ))

    return _DeterministicResult(
        skill_match=skill_score,
        keyword_match=keyword_score,
        experience_match=experience_score,
        education_match=education_score,
        overall_score=min(overall, 100),
        matching_skills=matching,
        missing_skills=missing,
        missing_technologies=missing_tech,
    )


# ---------------------------------------------------------------------------
# LLM narrative helper
# ---------------------------------------------------------------------------

def _generate_narrative(
    profile: CandidateProfile,
    deterministic: _DeterministicResult,
) -> ATSNarrative:
    """Ask the LLM for strengths / weaknesses / suggestions.

    Falls back to empty lists when the LLM is unavailable so scoring is
    never blocked by the LLM.
    """
    settings = get_settings()
    if not settings.groq_api_key:
        return ATSNarrative(
            strengths=["LLM narrative unavailable — GROQ_API_KEY is not set."],
            weaknesses=[],
            suggestions=["Configure GROQ_API_KEY for detailed narrative."],
        )

    candidate_facts = {
        "full_name": profile.full_name,
        "skills": profile.skills,
        "experience": profile.experience,
        "education": profile.education,
        "certifications": profile.certifications,
        "projects": profile.projects,
    }

    det_dict = {
        "overall_score": deterministic.overall_score,
        "skill_match": deterministic.skill_match,
        "keyword_match": deterministic.keyword_match,
        "experience_match": deterministic.experience_match,
        "education_match": deterministic.education_match,
        "matching_skills": deterministic.matching_skills,
        "missing_skills": deterministic.missing_skills,
        "missing_technologies": deterministic.missing_technologies,
    }

    try:
        raw = request_json_completion(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=build_ats_narrative_prompt(
                candidate_facts=candidate_facts,
                deterministic_result=det_dict,
            ),
        )
        return ATSNarrative.model_validate(raw)
    except (LLMRequestError, Exception):
        # Scoring is deterministic — narrative failure must not block the result
        return ATSNarrative(
            strengths=["Narrative generation failed. Deterministic scores are still valid."],
            weaknesses=[],
            suggestions=["Retry later for full narrative details."],
        )


# ---------------------------------------------------------------------------
# Public service
# ---------------------------------------------------------------------------

class ATSAnalysisService:
    """Creates and retrieves ATS compatibility reports."""

    def run_analysis(
        self,
        database_session: Session,
        *,
        job_id: str,
        candidate_id: str,
        force: bool = False,
    ) -> ATSAnalysis:
        """Compare a candidate profile against a job's analysis and persist the report."""

        # --- Resolve entities -------------------------------------------------
        candidate = database_session.get(CandidateProfile, candidate_id)
        if candidate is None:
            raise CandidateNotFoundError("Candidate profile not found.")

        job = database_session.get(Job, job_id)
        if job is None:
            raise JobNotFoundError("Job not found.")

        job_analysis = database_session.scalar(
            select(JobAnalysis).where(JobAnalysis.job_id == job_id)
        )
        if job_analysis is None:
            raise JobAnalysisNotFoundError(
                "No job analysis exists for this job. Run /api/v1/jobs/{job_id}/analyze first."
            )

        # --- Return cached result unless forcing re-analysis ------------------
        existing = database_session.scalar(
            select(ATSAnalysis).where(
                ATSAnalysis.candidate_profile_id == candidate_id,
                ATSAnalysis.job_analysis_id == job_analysis.id,
            )
        )
        if existing is not None and not force:
            return existing

        # --- Extract structured job data from stored JSON ---------------------
        extraction = JDAnalysisExtraction.model_validate(job_analysis.extracted_data)

        # --- Deterministic scoring --------------------------------------------
        deterministic = _compute_deterministic(candidate, extraction)

        # --- LLM narrative (non-blocking) -------------------------------------
        narrative = _generate_narrative(candidate, deterministic)

        # --- Persist -----------------------------------------------------------
        if existing is not None:
            # Update existing record
            existing.overall_score = deterministic.overall_score
            existing.skill_match = deterministic.skill_match
            existing.keyword_match = deterministic.keyword_match
            existing.education_match = deterministic.education_match
            existing.experience_match = deterministic.experience_match
            existing.matching_skills = deterministic.matching_skills
            existing.missing_skills = deterministic.missing_skills
            existing.missing_technologies = deterministic.missing_technologies
            existing.strengths = narrative.strengths
            existing.weaknesses = narrative.weaknesses
            existing.suggestions = narrative.suggestions
            analysis = existing
        else:
            analysis = ATSAnalysis(
                candidate_profile_id=candidate_id,
                job_analysis_id=job_analysis.id,
                overall_score=deterministic.overall_score,
                skill_match=deterministic.skill_match,
                keyword_match=deterministic.keyword_match,
                education_match=deterministic.education_match,
                experience_match=deterministic.experience_match,
                matching_skills=deterministic.matching_skills,
                missing_skills=deterministic.missing_skills,
                missing_technologies=deterministic.missing_technologies,
                strengths=narrative.strengths,
                weaknesses=narrative.weaknesses,
                suggestions=narrative.suggestions,
            )
            database_session.add(analysis)

        database_session.commit()
        database_session.refresh(analysis)
        return analysis

    @staticmethod
    def get_analysis_by_id(database_session: Session, *, analysis_id: str) -> ATSAnalysis:
        """Return one stored ATS analysis by its primary key."""
        analysis = database_session.get(ATSAnalysis, analysis_id)
        if analysis is None:
            raise ATSAnalysisNotFoundError("ATS analysis not found.")
        return analysis
