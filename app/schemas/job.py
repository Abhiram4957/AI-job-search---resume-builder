"""Pydantic schemas for job listings."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobSearchRequest(BaseModel):
    keywords: str = Field(min_length=1, max_length=255)
    location: str = Field(min_length=1, max_length=255)
    max_jobs: int = Field(default=10, ge=1, le=100)


class JobSearchResponse(BaseModel):
    jobs_found: int = Field(ge=0)
    new_jobs: int = Field(ge=0)
    duplicates: int = Field(ge=0)


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    company: str = Field(min_length=1, max_length=255)
    location: str | None = Field(default=None, max_length=255)
    source: str | None = Field(default=None, max_length=100)
    apply_url: str = Field(min_length=1, max_length=2048)
    description: str | None = None


class JobRead(JobCreate):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
