"""Pydantic schemas for Planner execution history."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PlannerStepExecutionRead(BaseModel):
    """Execution metadata for one Planner node."""

    model_config = ConfigDict(from_attributes=True)

    node: str = Field(validation_alias="node_name")
    status: str
    started_at: datetime
    completed_at: datetime | None = None
    duration_ms: int
    retry_count: int
    error_message: str | None = None


class PlannerExecutionRead(BaseModel):
    """Execution summary with nested step history."""

    model_config = ConfigDict(from_attributes=True)

    workflow_id: str
    candidate_id: str
    job_id: str
    status: str
    started_at: datetime
    completed_at: datetime | None = None
    duration_ms: int | None = None
    generated_resume_id: str | None = None
    application_id: str | None = None
    error_message: str | None = None
    steps: list[PlannerStepExecutionRead] = Field(default_factory=list)
