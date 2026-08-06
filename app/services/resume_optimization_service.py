"""Resume optimization service.

Generates an optimized resume *representation* (not a document) by:
1. Deterministically reordering skills, projects, experience, and certifications
   by relevance to the target job.
2. Using the LLM to produce an optimized professional summary, keyword plan,
   and actionable optimization notes.

Every piece of output is grounded in verified CandidateProfile data — nothing
is invented.
"""

from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.client import LLMRequestError, request_json_completion
from app.ai.prompts.resume_optimization import (
    MINIMAL_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_resume_optimization_prompt,
)
from app.core.config import get_settings
from app.models.ats_analysis import ATSAnalysis
from app.models.candidate_profile import CandidateProfile
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.models.resume_optimization import ResumeOptimization
from app.schemas.job_analysis import JDAnalysisExtraction
from app.schemas.resume_optimization import ResumeOptimizationLLMOutput


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

HIGH_SCORE_THRESHOLD = 90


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
    """Raised when no ATS analysis exists for the candidate+job pair."""


class ResumeOptimizationNotFoundError(ValueError):
    """Raised when the requested resume optimization does not exist."""


class ResumeOptimizationError(ValueError):
    """Raised when resume optimization cannot be completed."""


# ---------------------------------------------------------------------------
# Normalisation helpers (reused from ats_analysis_service pattern)
# ---------------------------------------------------------------------------

_CLEAN_RE = re.compile(r"[^a-z0-9#+.\s]")


def _normalise(text: str) -> str:
    """Lowercase, strip special chars except #, +, ., collapse whitespace."""
    return _CLEAN_RE.sub("", text.lower()).strip()


# ---------------------------------------------------------------------------
# Deterministic reordering
# ---------------------------------------------------------------------------

def _relevance_score(item: str, keywords: set[str]) -> int:
    """Count how many job-related keywords appear in the item text."""
    item_lower = item.lower()
    return sum(1 for kw in keywords if kw in item_lower)


def _reorder_by_relevance(items: list[str], keywords: set[str]) -> list[str]:
    """Sort items by descending relevance to job keywords, preserving original
    order as a tiebreaker."""
    if not keywords:
        return list(items)
    decorated = [(item, _relevance_score(item, keywords), idx) for idx, item in enumerate(items)]
    decorated.sort(key=lambda t: (-t[1], t[2]))
    return [item for item, _score, _idx in decorated]


def _reorder_skills(
    candidate_skills: list[str],
    required_skills: list[str],
    preferred_skills: list[str],
    technologies: list[str],
) -> list[str]:
    """Reorder skills: matching required first, then matching preferred, then
    matching technologies, then remaining — preserving sub-order."""
    required_norm = {_normalise(s) for s in required_skills}
    preferred_norm = {_normalise(s) for s in preferred_skills}
    tech_norm = {_normalise(s) for s in technologies}

    bucket_required: list[str] = []
    bucket_preferred: list[str] = []
    bucket_tech: list[str] = []
    bucket_other: list[str] = []

    for skill in candidate_skills:
        norm = _normalise(skill)
        if norm in required_norm:
            bucket_required.append(skill)
        elif norm in preferred_norm:
            bucket_preferred.append(skill)
        elif norm in tech_norm:
            bucket_tech.append(skill)
        else:
            bucket_other.append(skill)

    return bucket_required + bucket_preferred + bucket_tech + bucket_other


# ---------------------------------------------------------------------------
# LLM optimization helper
# ---------------------------------------------------------------------------

def _run_llm_optimization(
    profile: CandidateProfile,
    extraction: JDAnalysisExtraction,
    ats: ATSAnalysis,
    *,
    is_minimal: bool,
) -> ResumeOptimizationLLMOutput:
    """Call the LLM to generate the optimized representation."""
    settings = get_settings()
    if not settings.groq_api_key:
        raise ResumeOptimizationError(
            "GROQ_API_KEY is not configured. Set it in the environment before requesting optimization."
        )

    candidate_facts = {
        "full_name": profile.full_name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "skills": profile.skills,
        "experience": profile.experience,
        "education": profile.education,
        "projects": profile.projects,
        "certifications": profile.certifications,
        "achievements": profile.achievements,
    }

    job_analysis_dict = {
        "job_title": extraction.job_title,
        "company": extraction.company,
        "industry": extraction.industry,
        "required_skills": extraction.required_skills,
        "preferred_skills": extraction.preferred_skills,
        "technologies": extraction.technologies,
        "keywords": extraction.keywords,
        "responsibilities": extraction.responsibilities,
        "experience_required": extraction.experience_required,
        "education_required": extraction.education_required,
        "seniority_level": extraction.seniority_level,
    }

    ats_result = {
        "overall_score": ats.overall_score,
        "skill_match": ats.skill_match,
        "keyword_match": ats.keyword_match,
        "experience_match": ats.experience_match,
        "education_match": ats.education_match,
        "matching_skills": ats.matching_skills,
        "missing_skills": ats.missing_skills,
        "missing_technologies": ats.missing_technologies,
        "strengths": ats.strengths,
        "weaknesses": ats.weaknesses,
        "suggestions": ats.suggestions,
    }

    system = MINIMAL_SYSTEM_PROMPT if is_minimal else SYSTEM_PROMPT

    try:
        raw = request_json_completion(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            system_prompt=system,
            user_prompt=build_resume_optimization_prompt(
                candidate_facts=candidate_facts,
                job_analysis=job_analysis_dict,
                ats_result=ats_result,
                is_minimal=is_minimal,
            ),
        )
        return ResumeOptimizationLLMOutput.model_validate(raw)
    except LLMRequestError as error:
        raise ResumeOptimizationError(str(error)) from error
    except Exception as error:
        raise ResumeOptimizationError(
            "The LLM optimization response did not match the required JSON schema."
        ) from error


# ---------------------------------------------------------------------------
# Validation: ensure LLM didn't fabricate items
# ---------------------------------------------------------------------------

def _filter_to_verified(llm_items: list[str], candidate_items: list[str]) -> list[str]:
    """Keep only items from the LLM output that exist in the candidate's actual data.

    Uses case-insensitive, whitespace-stripped comparison.
    """
    candidate_norm = {_normalise(item): item for item in candidate_items}
    verified: list[str] = []
    seen: set[str] = set()

    for item in llm_items:
        norm = _normalise(item)
        if norm in candidate_norm and norm not in seen:
            verified.append(candidate_norm[norm])
            seen.add(norm)

    # Append any candidate items the LLM missed (so nothing is lost)
    for item in candidate_items:
        norm = _normalise(item)
        if norm not in seen:
            verified.append(item)
            seen.add(norm)

    return verified


# ---------------------------------------------------------------------------
# Public service
# ---------------------------------------------------------------------------

class ResumeOptimizationService:
    """Creates and retrieves optimized resume representations."""

    def optimize(
        self,
        database_session: Session,
        *,
        job_id: str,
        candidate_id: str,
        force: bool = False,
    ) -> ResumeOptimization:
        """Generate an optimized resume representation and persist it."""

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

        # Find the ATS analysis for this candidate + job_analysis pair
        ats = database_session.scalar(
            select(ATSAnalysis).where(
                ATSAnalysis.candidate_profile_id == candidate_id,
                ATSAnalysis.job_analysis_id == job_analysis.id,
            )
        )
        if ats is None:
            raise ATSAnalysisNotFoundError(
                "No ATS analysis exists for this candidate+job pair. "
                "Run POST /api/v1/jobs/{job_id}/ats-analysis?candidate_id=... first."
            )

        # --- Return cached result unless forcing re-optimization --------------
        existing = database_session.scalar(
            select(ResumeOptimization).where(
                ResumeOptimization.candidate_profile_id == candidate_id,
                ResumeOptimization.job_id == job_id,
                ResumeOptimization.ats_analysis_id == ats.id,
            )
        )
        if existing is not None and not force:
            return existing

        # --- Extract structured job data --------------------------------------
        extraction = JDAnalysisExtraction.model_validate(job_analysis.extracted_data)

        # --- Determine optimization level -------------------------------------
        is_minimal = ats.overall_score >= HIGH_SCORE_THRESHOLD

        # --- Deterministic reordering (fallback base) -------------------------
        job_keywords: set[str] = set()
        for kw_list in [extraction.required_skills, extraction.preferred_skills,
                        extraction.technologies, extraction.keywords]:
            job_keywords.update(kw.lower() for kw in kw_list)

        det_skills = _reorder_skills(
            candidate.skills,
            extraction.required_skills,
            extraction.preferred_skills,
            extraction.technologies,
        )
        det_projects = _reorder_by_relevance(candidate.projects, job_keywords)
        det_experience = _reorder_by_relevance(candidate.experience, job_keywords)
        det_certifications = _reorder_by_relevance(candidate.certifications, job_keywords)

        # --- LLM optimization -------------------------------------------------
        try:
            llm_output = _run_llm_optimization(candidate, extraction, ats, is_minimal=is_minimal)

            # Validate LLM output against verified candidate data
            optimized_skills = _filter_to_verified(llm_output.optimized_skills, candidate.skills)
            optimized_projects = _filter_to_verified(llm_output.project_order, candidate.projects)
            optimized_experience = _filter_to_verified(llm_output.experience_order, candidate.experience)
            optimized_certifications = _filter_to_verified(
                llm_output.certification_order, candidate.certifications
            )
            optimized_summary = llm_output.optimized_summary
            keyword_plan = llm_output.keyword_plan
            optimization_notes = llm_output.optimization_notes

        except ResumeOptimizationError:
            # LLM failed — fall back to deterministic-only result
            optimized_skills = det_skills
            optimized_projects = det_projects
            optimized_experience = det_experience
            optimized_certifications = det_certifications
            optimized_summary = (
                f"{candidate.full_name} — Resume optimized via deterministic reordering. "
                f"LLM unavailable for summary generation."
            )
            keyword_plan = sorted(job_keywords) if job_keywords else []
            optimization_notes = [
                "LLM was unavailable. Items have been reordered by job relevance deterministically.",
                "Re-run with a valid GROQ_API_KEY for full optimization with a professional summary.",
            ]

        # --- Persist -----------------------------------------------------------
        if existing is not None:
            existing.ats_analysis_id = ats.id
            existing.optimized_summary = optimized_summary
            existing.optimized_skills = optimized_skills
            existing.optimized_projects = optimized_projects
            existing.optimized_experience = optimized_experience
            existing.optimized_certifications = optimized_certifications
            existing.keyword_plan = keyword_plan
            existing.optimization_notes = optimization_notes
            optimization = existing
        else:
            optimization = ResumeOptimization(
                candidate_profile_id=candidate_id,
                job_id=job_id,
                ats_analysis_id=ats.id,
                optimized_summary=optimized_summary,
                optimized_skills=optimized_skills,
                optimized_projects=optimized_projects,
                optimized_experience=optimized_experience,
                optimized_certifications=optimized_certifications,
                keyword_plan=keyword_plan,
                optimization_notes=optimization_notes,
            )
            database_session.add(optimization)

        database_session.commit()
        database_session.refresh(optimization)
        return optimization

    @staticmethod
    def get_by_id(database_session: Session, *, optimization_id: str) -> ResumeOptimization:
        """Return one stored resume optimization by its primary key."""
        optimization = database_session.get(ResumeOptimization, optimization_id)
        if optimization is None:
            raise ResumeOptimizationNotFoundError("Resume optimization not found.")
        return optimization
