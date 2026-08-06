"""LangGraph Planner State definition."""

from __future__ import annotations

from typing import Any, Optional, TypedDict


class ExecutionStepLog(TypedDict):
    """Log entry for an individual node execution."""

    node: str
    status: str  # SUCCESS, FAILURE, RETRY
    start_time: str
    end_time: str
    duration_ms: int
    error_message: Optional[str]


class PlannerState(TypedDict):
    """The LangGraph state object that tracks workflow progress and outputs."""

    workflow_id: str
    candidate_id: str
    job_id: str

    candidate_profile: Optional[dict[str, Any]]
    job: Optional[dict[str, Any]]
    job_analysis: Optional[dict[str, Any]]
    ats_analysis: Optional[dict[str, Any]]
    resume_optimization: Optional[dict[str, Any]]
    resume_review: Optional[dict[str, Any]]
    generated_resume: Optional[dict[str, Any]]

    current_step: str
    execution_status: str  # SUCCESS, REVISION_REQUIRED, FAILED
    execution_log: list[ExecutionStepLog]
    errors: list[str]
    started_at: Optional[str]
    completed_at: Optional[str]
