"""Resume Critic service for independent optimization review.

Verifies the optimized resume representation against candidate profile facts
and job analysis requirements. Generates a review using the LLM critic prompt
or deterministic rule-based checks as a fallback.
"""

from __future__ import annotations

import re
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.client import LLMRequestError, request_json_completion
from app.ai.prompts.resume_critic import SYSTEM_PROMPT, build_resume_critic_prompt
from app.core.config import get_settings
from app.models.ats_analysis import ATSAnalysis
from app.models.candidate_profile import CandidateProfile
from app.models.job_analysis import JobAnalysis
from app.models.resume_optimization import ResumeOptimization
from app.models.resume_critic_review import ResumeCriticReview
from app.schemas.job_analysis import JDAnalysisExtraction
from app.schemas.resume_critic import ResumeCriticLLMOutput


# ---------------------------------------------------------------------------
# Error types
# ---------------------------------------------------------------------------

class ResumeOptimizationNotFoundError(ValueError):
    """Raised when the requested resume optimization record does not exist."""


class ResumeCriticReviewNotFoundError(ValueError):
    """Raised when the requested review record does not exist."""


class ResumeCriticError(ValueError):
    """Raised when review generation cannot be completed."""


# ---------------------------------------------------------------------------
# Helper: check for fabrications deterministically
# ---------------------------------------------------------------------------

_CLEAN_RE = re.compile(r"[^a-z0-9#+.\s]")


def _normalise(text: str) -> str:
    return _CLEAN_RE.sub("", text.lower()).strip()


def _check_hallucinations(
    profile: CandidateProfile,
    opt: ResumeOptimization,
) -> tuple[int, list[str]]:
    """Determine a score out of 100 based on any unauthorized entries in optimized fields.

    Also returns a list of specific warning comments if fabrications are found.
    """
    candidate_skills = {_normalise(s) for s in profile.skills}
    candidate_projects = {_normalise(p) for p in profile.projects}
    candidate_experience = {_normalise(e) for e in profile.experience}
    candidate_certifications = {_normalise(c) for c in profile.certifications}

    warnings: list[str] = []
    issues = 0

    # Check skills
    for s in opt.optimized_skills:
        if _normalise(s) not in candidate_skills:
            warnings.append(f"Skill '{s}' was not found in the original profile.")
            issues += 1

    # Check projects
    for p in opt.optimized_projects:
        if _normalise(p) not in candidate_projects:
            warnings.append(f"Project '{p}' was not found in the original profile.")
            issues += 1

    # Check experience
    for e in opt.optimized_experience:
        if _normalise(e) not in candidate_experience:
            warnings.append(f"Experience entry '{e}' was not found in the original profile.")
            issues += 1

    # Check certifications
    for c in opt.optimized_certifications:
        if _normalise(c) not in candidate_certifications:
            warnings.append(f"Certification '{c}' was not found in the original profile.")
            issues += 1

    if issues == 0:
        return 100, []

    score = max(0, 100 - (issues * 15))
    return score, warnings


# ---------------------------------------------------------------------------
# Public service class
# ---------------------------------------------------------------------------

class ResumeCriticService:
    """Independent reviewer for optimized resumes."""

    def review_optimization(
        self,
        database_session: Session,
        *,
        resume_optimization_id: str,
        force: bool = False,
    ) -> ResumeCriticReview:
        """Evaluate the optimized resume, verify facts, and persist a structured review."""

        # --- Resolve optimization record --------------------------------------
        opt = database_session.get(ResumeOptimization, resume_optimization_id)
        if opt is None:
            raise ResumeOptimizationNotFoundError("Resume optimization not found.")

        # --- Return existing review unless force=True -------------------------
        existing = database_session.scalar(
            select(ResumeCriticReview).where(
                ResumeCriticReview.resume_optimization_id == resume_optimization_id
            )
        )
        if existing is not None and not force:
            return existing

        # --- Resolve related records ------------------------------------------
        candidate = database_session.get(CandidateProfile, opt.candidate_profile_id)
        if candidate is None:
            raise ResumeCriticError("Candidate profile linked to optimization no longer exists.")

        ats = database_session.get(ATSAnalysis, opt.ats_analysis_id)
        if ats is None:
            raise ResumeCriticError("ATS analysis linked to optimization no longer exists.")

        job_analysis = database_session.scalar(
            select(JobAnalysis).where(JobAnalysis.job_id == opt.job_id)
        )
        if job_analysis is None:
            raise ResumeCriticError("Job analysis linked to optimization no longer exists.")

        # --- Run deterministic checks first -----------------------------------
        hallucination_score, deterministic_warnings = _check_hallucinations(candidate, opt)

        # --- LLM Review -------------------------------------------------------
        settings = get_settings()
        if not settings.groq_api_key:
            # Fallback to pure deterministic review if Groq is down
            overall_status = "REVISION_REQUIRED" if hallucination_score < 100 else "PASS"
            critic_comments = ["Evaluated using deterministic fallback review."]
            if hallucination_score == 100:
                critic_comments.append("All sections are verified against candidate facts.")
            else:
                critic_comments.append("Potential fabrications detected in optimized resume.")

            review = ResumeCriticReview(
                resume_optimization_id=resume_optimization_id,
                overall_status=overall_status,
                ats_score=ats.overall_score,
                grammar_score=90,  # default placeholder
                readability_score=85,  # default placeholder
                keyword_score=ats.keyword_match,
                hallucination_score=hallucination_score,
                missing_keywords=ats.missing_technologies,
                missing_skills=ats.missing_skills,
                critic_comments=critic_comments,
                revision_requests=deterministic_warnings,
            )
            database_session.add(review)
            database_session.commit()
            database_session.refresh(review)
            return review

        # Format objects for prompt context
        candidate_facts = {
            "skills": candidate.skills,
            "experience": candidate.experience,
            "education": candidate.education,
            "projects": candidate.projects,
            "certifications": candidate.certifications,
        }

        extraction = JDAnalysisExtraction.model_validate(job_analysis.extracted_data)
        job_analysis_dict = {
            "required_skills": extraction.required_skills,
            "preferred_skills": extraction.preferred_skills,
            "technologies": extraction.technologies,
            "keywords": extraction.keywords,
        }

        ats_analysis_dict = {
            "overall_score": ats.overall_score,
            "skill_match": ats.skill_match,
            "keyword_match": ats.keyword_match,
            "matching_skills": ats.matching_skills,
            "missing_skills": ats.missing_skills,
            "missing_technologies": ats.missing_technologies,
        }

        optimized_resume_dict = {
            "optimized_summary": opt.optimized_summary,
            "optimized_skills": opt.optimized_skills,
            "optimized_projects": opt.optimized_projects,
            "optimized_experience": opt.optimized_experience,
            "optimized_certifications": opt.optimized_certifications,
            "keyword_plan": opt.keyword_plan,
        }

        try:
            raw = request_json_completion(
                api_key=settings.groq_api_key,
                model=settings.groq_model,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=build_resume_critic_prompt(
                    candidate_facts=candidate_facts,
                    job_analysis=job_analysis_dict,
                    ats_analysis=ats_analysis_dict,
                    optimized_resume=optimized_resume_dict,
                ),
            )
            llm_output = ResumeCriticLLMOutput.model_validate(raw)

            # Override/adjust status and hallucination score if our deterministic check failed
            final_hallucination_score = min(llm_output.hallucination_score, hallucination_score)
            final_status = llm_output.overall_status
            final_revisions = list(llm_output.revision_requests)

            if hallucination_score < 100:
                final_status = "REVISION_REQUIRED"
                for warn in deterministic_warnings:
                    if warn not in final_revisions:
                        final_revisions.append(warn)

        except (LLMRequestError, Exception) as error:
            raise ResumeCriticError(f"LLM critique failed: {str(error)}") from error

        # --- Persist review ----------------------------------------------------
        if existing is not None:
            existing.overall_status = final_status
            existing.ats_score = llm_output.ats_score
            existing.grammar_score = llm_output.grammar_score
            existing.readability_score = llm_output.readability_score
            existing.keyword_score = llm_output.keyword_score
            existing.hallucination_score = final_hallucination_score
            existing.missing_keywords = llm_output.missing_keywords
            existing.missing_skills = llm_output.missing_skills
            existing.critic_comments = llm_output.critic_comments
            existing.revision_requests = final_revisions
            review = existing
        else:
            review = ResumeCriticReview(
                resume_optimization_id=resume_optimization_id,
                overall_status=final_status,
                ats_score=llm_output.ats_score,
                grammar_score=llm_output.grammar_score,
                readability_score=llm_output.readability_score,
                keyword_score=llm_output.keyword_score,
                hallucination_score=final_hallucination_score,
                missing_keywords=llm_output.missing_keywords,
                missing_skills=llm_output.missing_skills,
                critic_comments=llm_output.critic_comments,
                revision_requests=final_revisions,
            )
            database_session.add(review)

        database_session.commit()
        database_session.refresh(review)
        return review

    @staticmethod
    def get_review_by_id(database_session: Session, *, review_id: str) -> ResumeCriticReview:
        """Return one stored review by primary key."""
        review = database_session.get(ResumeCriticReview, review_id)
        if review is None:
            raise ResumeCriticReviewNotFoundError("Resume critic review not found.")
        return review
