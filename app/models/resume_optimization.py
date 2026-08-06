"""Optimized resume representation database model."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ResumeOptimization(Base):
    """Stored optimized resume representation for one candidate against one job."""

    __tablename__ = "resume_optimizations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    candidate_profile_id: Mapped[str] = mapped_column(
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[str] = mapped_column(
        ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ats_analysis_id: Mapped[str] = mapped_column(
        ForeignKey("ats_analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    optimized_summary: Mapped[str] = mapped_column(Text, nullable=False)
    optimized_skills: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    optimized_projects: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    optimized_experience: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    optimized_certifications: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    keyword_plan: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    optimization_notes: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
