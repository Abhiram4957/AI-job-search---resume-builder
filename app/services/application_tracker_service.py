"""Smart application tracking service."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.ats_analysis import ATSAnalysis
from app.models.candidate_profile import CandidateProfile
from app.models.generated_resume import GeneratedResume
from app.models.job import Job
from app.models.resume_critic_review import ResumeCriticReview
from app.models.resume_optimization import ResumeOptimization
from app.schemas.application import APPLICATION_STATUSES, ApplicationAnalytics, ApplicationCreate, ApplicationUpdate


class ApplicationTrackerError(ValueError):
    """Base error for application tracking failures."""


class ApplicationNotFoundError(ApplicationTrackerError):
    """Raised when an application record does not exist."""


class ApplicationValidationError(ApplicationTrackerError):
    """Raised when application tracking links are invalid."""


class ApplicationTrackerService:
    """Creates, updates, lists, and analyzes tracked job applications."""

    def create(self, database_session: Session, payload: ApplicationCreate) -> Application:
        """Create one tracked application linked to existing AgentHire records."""
        self._validate_status(payload.application_status)
        linked = self._resolve_links(
            database_session,
            candidate_id=payload.candidate_id,
            job_id=payload.job_id,
            generated_resume_id=payload.generated_resume_id,
            ats_analysis_id=payload.ats_analysis_id,
            resume_optimization_id=payload.resume_optimization_id,
            resume_review_id=payload.resume_review_id,
        )

        application = Application(
            candidate_profile_id=payload.candidate_id,
            job_id=payload.job_id,
            generated_resume_id=linked["generated_resume_id"],
            ats_analysis_id=linked["ats_analysis_id"],
            resume_optimization_id=linked["resume_optimization_id"],
            resume_review_id=linked["resume_review_id"],
            legacy_status=payload.application_status,
            legacy_applied_at=payload.application_date,
            application_status=payload.application_status,
            application_date=payload.application_date,
            resume_version_label=payload.resume_version or linked["resume_version"],
            notes=payload.notes,
            recruiter_name=payload.recruiter_name,
            recruiter_email=payload.recruiter_email,
            interview_date=payload.interview_date,
            follow_up_date=payload.follow_up_date,
            rejection_reason=payload.rejection_reason,
        )
        database_session.add(application)
        database_session.commit()
        database_session.refresh(application)
        return application

    @staticmethod
    def list_all(database_session: Session) -> list[Application]:
        """Return all tracked applications, newest first."""
        return list(database_session.scalars(select(Application).order_by(Application.created_at.desc())).all())

    @staticmethod
    def get_by_id(database_session: Session, *, application_id: str) -> Application:
        """Return one tracked application by ID."""
        application = database_session.get(Application, application_id)
        if application is None:
            raise ApplicationNotFoundError("Application not found.")
        return application

    def update(self, database_session: Session, *, application_id: str, payload: ApplicationUpdate) -> Application:
        """Update mutable tracking fields on an application."""
        application = self.get_by_id(database_session, application_id=application_id)
        update_data = payload.model_dump(exclude_unset=True)

        if "application_status" in update_data and update_data["application_status"] is not None:
            self._validate_status(update_data["application_status"])

        link_fields = {
            "generated_resume_id",
            "ats_analysis_id",
            "resume_optimization_id",
            "resume_review_id",
        }
        if link_fields.intersection(update_data):
            linked = self._resolve_links(
                database_session,
                candidate_id=application.candidate_profile_id,
                job_id=application.job_id,
                generated_resume_id=update_data.get("generated_resume_id", application.generated_resume_id),
                ats_analysis_id=update_data.get("ats_analysis_id", application.ats_analysis_id),
                resume_optimization_id=update_data.get("resume_optimization_id", application.resume_optimization_id),
                resume_review_id=update_data.get("resume_review_id", application.resume_review_id),
            )
            application.generated_resume_id = linked["generated_resume_id"]
            application.ats_analysis_id = linked["ats_analysis_id"]
            application.resume_optimization_id = linked["resume_optimization_id"]
            application.resume_review_id = linked["resume_review_id"]
            if "resume_version" not in update_data and linked["resume_version"]:
                application.resume_version_label = linked["resume_version"]

        scalar_fields = {
            "application_date": "application_date",
            "application_status": "application_status",
            "resume_version": "resume_version_label",
            "notes": "notes",
            "recruiter_name": "recruiter_name",
            "recruiter_email": "recruiter_email",
            "interview_date": "interview_date",
            "follow_up_date": "follow_up_date",
            "rejection_reason": "rejection_reason",
        }
        for incoming_name, model_name in scalar_fields.items():
            if incoming_name in update_data:
                setattr(application, model_name, update_data[incoming_name])

        if "application_status" in update_data:
            application.legacy_status = update_data["application_status"]
        if "application_date" in update_data:
            application.legacy_applied_at = update_data["application_date"]

        database_session.commit()
        database_session.refresh(application)
        return application

    def delete(self, database_session: Session, *, application_id: str) -> None:
        """Delete one tracked application."""
        application = self.get_by_id(database_session, application_id=application_id)
        database_session.delete(application)
        database_session.commit()

    @staticmethod
    def analytics(database_session: Session) -> ApplicationAnalytics:
        """Return aggregate application funnel metrics."""
        counts = dict(
            database_session.execute(
                select(Application.application_status, func.count(Application.id)).group_by(Application.application_status)
            ).all()
        )
        total = sum(counts.values())
        applied = sum(counts.get(status, 0) for status in ("Applied", "Viewed", "Shortlisted", "Interview Scheduled", "Offer Received", "Accepted", "Rejected"))
        shortlisted = sum(counts.get(status, 0) for status in ("Shortlisted", "Interview Scheduled", "Offer Received", "Accepted"))
        interviews = sum(counts.get(status, 0) for status in ("Interview Scheduled", "Offer Received", "Accepted"))
        offers = sum(counts.get(status, 0) for status in ("Offer Received", "Accepted"))
        rejected = counts.get("Rejected", 0)
        accepted = counts.get("Accepted", 0)

        return ApplicationAnalytics(
            total=total,
            applied=applied,
            shortlisted=shortlisted,
            interviews=interviews,
            offers=offers,
            rejected=rejected,
            acceptance_rate=round((accepted / applied) * 100, 1) if applied else 0.0,
            interview_rate=round((interviews / applied) * 100, 1) if applied else 0.0,
        )

    @staticmethod
    def _validate_status(status: str) -> None:
        if status not in APPLICATION_STATUSES:
            allowed = ", ".join(sorted(APPLICATION_STATUSES))
            raise ApplicationValidationError(f"Invalid application status. Allowed statuses: {allowed}.")

    def _resolve_links(
        self,
        database_session: Session,
        *,
        candidate_id: str,
        job_id: str,
        generated_resume_id: str | None,
        ats_analysis_id: str | None,
        resume_optimization_id: str | None,
        resume_review_id: str | None,
    ) -> dict[str, str | None]:
        candidate = database_session.get(CandidateProfile, candidate_id)
        if candidate is None:
            raise ApplicationValidationError("Candidate profile not found.")
        job = database_session.get(Job, job_id)
        if job is None:
            raise ApplicationValidationError("Job not found.")

        resume_version: str | None = None
        if generated_resume_id:
            generated = database_session.get(GeneratedResume, generated_resume_id)
            if generated is None:
                raise ApplicationValidationError("Generated resume not found.")
            optimization = database_session.get(ResumeOptimization, generated.resume_optimization_id)
            if optimization is None:
                raise ApplicationValidationError("Generated resume is linked to a missing optimization.")
            if optimization.candidate_profile_id != candidate_id or optimization.job_id != job_id:
                raise ApplicationValidationError("Generated resume does not belong to this candidate and job.")
            generated_resume_id = generated.id
            resume_optimization_id = resume_optimization_id or optimization.id
            ats_analysis_id = ats_analysis_id or optimization.ats_analysis_id
            resume_review_id = resume_review_id or generated.review_id
            resume_version = generated.template_name

        if ats_analysis_id and database_session.get(ATSAnalysis, ats_analysis_id) is None:
            raise ApplicationValidationError("ATS analysis not found.")
        if resume_optimization_id:
            optimization = database_session.get(ResumeOptimization, resume_optimization_id)
            if optimization is None:
                raise ApplicationValidationError("Resume optimization not found.")
            if optimization.candidate_profile_id != candidate_id or optimization.job_id != job_id:
                raise ApplicationValidationError("Resume optimization does not belong to this candidate and job.")
        if resume_review_id and database_session.get(ResumeCriticReview, resume_review_id) is None:
            raise ApplicationValidationError("Resume critic review not found.")

        return {
            "generated_resume_id": generated_resume_id,
            "ats_analysis_id": ats_analysis_id,
            "resume_optimization_id": resume_optimization_id,
            "resume_review_id": resume_review_id,
            "resume_version": resume_version,
        }
