"""Application tracking database model."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Application(Base):
    """A candidate's application record for a specific job."""

    __tablename__ = "applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    candidate_profile_id: Mapped[str] = mapped_column(
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[str] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_version_id: Mapped[str | None] = mapped_column(
        ForeignKey("resume_versions.id", ondelete="SET NULL"), nullable=True
    )
    generated_resume_id: Mapped[str | None] = mapped_column(
        ForeignKey("generated_resumes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    ats_analysis_id: Mapped[str | None] = mapped_column(
        ForeignKey("ats_analyses.id", ondelete="SET NULL"), nullable=True, index=True
    )
    resume_optimization_id: Mapped[str | None] = mapped_column(
        ForeignKey("resume_optimizations.id", ondelete="SET NULL"), nullable=True, index=True
    )
    resume_review_id: Mapped[str | None] = mapped_column(
        ForeignKey("resume_critic_reviews.id", ondelete="SET NULL"), nullable=True, index=True
    )
    legacy_status: Mapped[str] = mapped_column("status", String(100), nullable=False, default="Saved")
    legacy_applied_at: Mapped[datetime | None] = mapped_column("applied_at", DateTime(timezone=True), nullable=True)
    application_status: Mapped[str] = mapped_column(String(100), nullable=False, default="Saved")
    application_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resume_version_label: Mapped[str | None] = mapped_column("resume_version", String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recruiter_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    recruiter_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    interview_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    follow_up_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    candidate_profile: Mapped["CandidateProfile"] = relationship(back_populates="applications")
    job: Mapped["Job"] = relationship(back_populates="applications")
    resume_version: Mapped["ResumeVersion | None"] = relationship(back_populates="applications")

    @property
    def candidate_id(self) -> str:
        """Expose the Phase 4 API name while preserving the existing FK column."""
        return self.candidate_profile_id

    @property
    def status(self) -> str:
        """Backward-compatible alias for older application status callers."""
        return self.application_status

    @property
    def applied_at(self) -> datetime | None:
        """Backward-compatible alias for older applied date callers."""
        return self.application_date
