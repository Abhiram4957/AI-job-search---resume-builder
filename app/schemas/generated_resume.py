"""Pydantic schemas for Generated Resumes."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResumeGenerateRequest(BaseModel):
    """Input payload for generating a resume from an approved optimization."""

    template: str = Field(default="modern", description="Template name, e.g. 'modern' or 'ats_simple'.")


class GeneratedResumeRead(BaseModel):
    """Stored generated resume file metadata returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    resume_optimization_id: str
    review_id: str
    docx_path: str
    pdf_path: str
    template_name: str
    created_at: datetime
