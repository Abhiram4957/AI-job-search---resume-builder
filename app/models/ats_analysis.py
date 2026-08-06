"""Deterministic ATS compatibility report database model."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ATSAnalysis(Base):
    """Stored ATS compatibility report for one candidate and analyzed job."""

    __tablename__ = "ats_analyses"
    __table_args__ = (UniqueConstraint("candidate_profile_id", "job_analysis_id"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    candidate_profile_id: Mapped[str] = mapped_column(
        ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_analysis_id: Mapped[str] = mapped_column(
        ForeignKey("job_analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    overall_score: Mapped[int] = mapped_column(Integer, nullable=False)
    skill_match: Mapped[int] = mapped_column(Integer, nullable=False)
    keyword_match: Mapped[int] = mapped_column(Integer, nullable=False)
    education_match: Mapped[int] = mapped_column(Integer, nullable=False)
    experience_match: Mapped[int] = mapped_column(Integer, nullable=False)
    matching_skills: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    missing_skills: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    missing_technologies: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    strengths: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    weaknesses: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    suggestions: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
