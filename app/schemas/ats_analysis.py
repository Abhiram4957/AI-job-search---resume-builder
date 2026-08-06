"""Pydantic schemas for ATS compatibility reports."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ATSNarrative(BaseModel):
    """LLM-generated narrative fields that cannot alter deterministic scoring."""

    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class ATSAnalysisRead(ATSNarrative):
    """Stored deterministic ATS results and validated explanatory narrative."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    candidate_profile_id: str
    job_analysis_id: str
    overall_score: int = Field(ge=0, le=100)
    skill_match: int = Field(ge=0, le=100)
    keyword_match: int = Field(ge=0, le=100)
    education_match: int = Field(ge=0, le=100)
    experience_match: int = Field(ge=0, le=100)
    matching_skills: list[str]
    missing_skills: list[str]
    missing_technologies: list[str]
    created_at: datetime
