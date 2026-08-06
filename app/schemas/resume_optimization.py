"""Pydantic schemas for resume optimization representations."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResumeOptimizationLLMOutput(BaseModel):
    """Validated shape returned by the resume optimization LLM prompt."""

    optimized_summary: str = Field(min_length=1, max_length=3000)
    optimized_skills: list[str] = Field(default_factory=list)
    project_order: list[str] = Field(default_factory=list)
    experience_order: list[str] = Field(default_factory=list)
    certification_order: list[str] = Field(default_factory=list)
    keyword_plan: list[str] = Field(default_factory=list)
    optimization_notes: list[str] = Field(default_factory=list)


class ResumeOptimizationRead(BaseModel):
    """Stored optimized resume representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    candidate_profile_id: str
    job_id: str
    ats_analysis_id: str
    optimized_summary: str
    optimized_skills: list[str]
    optimized_projects: list[str]
    optimized_experience: list[str]
    optimized_certifications: list[str]
    keyword_plan: list[str]
    optimization_notes: list[str]
    created_at: datetime
    updated_at: datetime
