"""Pydantic schemas for resume versions."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResumeVersionCreate(BaseModel):
    candidate_profile_id: str
    name: str = Field(min_length=1, max_length=255)
    file_path: str = Field(min_length=1, max_length=1024)


class ResumeVersionRead(ResumeVersionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
