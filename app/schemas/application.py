"""Pydantic schemas for smart application tracking records."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


ApplicationStatus = Literal[
    "Saved",
    "Applied",
    "Viewed",
    "Shortlisted",
    "Interview Scheduled",
    "Rejected",
    "Offer Received",
    "Accepted",
    "Withdrawn",
]

APPLICATION_STATUSES = {
    "Saved",
    "Applied",
    "Viewed",
    "Shortlisted",
    "Interview Scheduled",
    "Rejected",
    "Offer Received",
    "Accepted",
    "Withdrawn",
}


class ApplicationCreate(BaseModel):
    """Payload for creating a tracked application."""

    candidate_id: str = Field(min_length=1)
    job_id: str = Field(min_length=1)
    generated_resume_id: str | None = None
    ats_analysis_id: str | None = None
    resume_optimization_id: str | None = None
    resume_review_id: str | None = None
    application_date: datetime | None = None
    application_status: ApplicationStatus = "Saved"
    resume_version: str | None = Field(default=None, max_length=100)
    notes: str | None = None
    recruiter_name: str | None = Field(default=None, max_length=255)
    recruiter_email: str | None = Field(default=None, max_length=255)
    interview_date: datetime | None = None
    follow_up_date: datetime | None = None
    rejection_reason: str | None = None


class ApplicationUpdate(BaseModel):
    """Payload for updating mutable application tracking fields."""

    generated_resume_id: str | None = None
    ats_analysis_id: str | None = None
    resume_optimization_id: str | None = None
    resume_review_id: str | None = None
    application_date: datetime | None = None
    application_status: ApplicationStatus | None = None
    resume_version: str | None = Field(default=None, max_length=100)
    notes: str | None = None
    recruiter_name: str | None = Field(default=None, max_length=255)
    recruiter_email: str | None = Field(default=None, max_length=255)
    interview_date: datetime | None = None
    follow_up_date: datetime | None = None
    rejection_reason: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def allow_explicit_nulls(cls, value):
        return value


class ApplicationRead(BaseModel):
    """Tracked application returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    candidate_id: str
    job_id: str
    generated_resume_id: str | None = None
    ats_analysis_id: str | None = None
    resume_optimization_id: str | None = None
    resume_review_id: str | None = None
    application_date: datetime | None = None
    application_status: str
    resume_version: str | None = Field(default=None, validation_alias="resume_version_label")
    notes: str | None = None
    recruiter_name: str | None = None
    recruiter_email: str | None = None
    interview_date: datetime | None = None
    follow_up_date: datetime | None = None
    rejection_reason: str | None = None
    created_at: datetime
    updated_at: datetime


class ApplicationAnalytics(BaseModel):
    """Aggregate application tracking metrics."""

    total: int
    applied: int
    shortlisted: int
    interviews: int
    offers: int
    rejected: int
    acceptance_rate: float
    interview_rate: float
