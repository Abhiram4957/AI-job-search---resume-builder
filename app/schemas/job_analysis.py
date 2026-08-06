"""Pydantic schemas for validated job-description analysis data."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JDAnalysisExtraction(BaseModel):
    """Structured fields returned by the JD analysis LLM."""

    job_title: str | None = Field(default=None, max_length=255)
    company: str | None = Field(default=None, max_length=255)
    industry: str | None = Field(default=None, max_length=255)
    employment_type: str | None = Field(default=None, max_length=100)
    experience_required: str | None = Field(default=None, max_length=255)
    education_required: str | None = Field(default=None, max_length=500)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    seniority_level: str | None = Field(default=None, max_length=100)
    work_mode: str | None = Field(default=None, max_length=100)
    salary: str | None = Field(default=None, max_length=255)
    summary: str = Field(min_length=1, max_length=2000)


class JobAnalysisRead(JDAnalysisExtraction):
    """Structured job analysis returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    job_id: str
    created_at: datetime
    updated_at: datetime
