"""LLM-backed, validated job-description analysis service."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.client import LLMRequestError, request_json_completion
from app.ai.prompts.jd_analysis import SYSTEM_PROMPT, build_jd_analysis_prompt
from app.core.config import get_settings
from app.models.job import Job
from app.models.job_analysis import JobAnalysis
from app.schemas.job_analysis import JDAnalysisExtraction


class JobNotFoundError(ValueError):
    """Raised when a requested job does not exist."""


class JDAnalysisError(ValueError):
    """Raised when job-description analysis cannot be completed or validated."""


class JDAnalysisService:
    """Creates and retrieves one validated analysis for each stored job."""

    def analyze_job(self, database_session: Session, *, job_id: str, force: bool = False) -> JobAnalysis:
        """Return a stored analysis or create a validated LLM analysis for a job."""
        job = database_session.get(Job, job_id)
        if job is None:
            raise JobNotFoundError("Job not found.")

        existing_analysis = database_session.scalar(
            select(JobAnalysis).where(JobAnalysis.job_id == job_id)
        )
        if existing_analysis is not None and not force:
            return existing_analysis

        if not job.description or not job.description.strip():
            raise JDAnalysisError("This job has no description available for analysis.")

        settings = get_settings()
        if not settings.groq_api_key:
            raise JDAnalysisError(
                "GROQ_API_KEY is not configured. Set it in the environment before requesting JD analysis."
            )

        try:
            response_data = request_json_completion(
                api_key=settings.groq_api_key,
                model=settings.groq_model,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=build_jd_analysis_prompt(job),
            )
            extracted = JDAnalysisExtraction.model_validate(response_data)
        except LLMRequestError as error:
            raise JDAnalysisError(str(error)) from error
        except Exception as error:
            raise JDAnalysisError("The LLM analysis did not match the required JSON schema.") from error

        if existing_analysis is None:
            analysis = JobAnalysis(job_id=job.id, extracted_data=extracted.model_dump(mode="json"))
            database_session.add(analysis)
        else:
            analysis = existing_analysis
            analysis.extracted_data = extracted.model_dump(mode="json")

        database_session.commit()
        database_session.refresh(analysis)
        return analysis

    @staticmethod
    def get_analysis(database_session: Session, *, job_id: str) -> JobAnalysis:
        """Return the stored analysis for a job, if present."""
        job = database_session.get(Job, job_id)
        if job is None:
            raise JobNotFoundError("Job not found.")
        analysis = database_session.scalar(select(JobAnalysis).where(JobAnalysis.job_id == job_id))
        if analysis is None:
            raise JDAnalysisError("No analysis exists for this job yet.")
        return analysis
