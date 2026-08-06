"""Service facade for running the Planner Agent workflow."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.planner.state import ExecutionStepLog, PlannerState
from app.planner.workflow import planner_workflow
from app.schemas.application import ApplicationCreate, ApplicationStatus
from app.services.application_tracker_service import ApplicationTrackerService
from app.services.planner_execution_service import PlannerExecutionService


class PlannerRunRequest(BaseModel):
    """Request payload for executing the planner workflow."""

    candidate_id: str = Field(min_length=1)
    job_id: str = Field(min_length=1)
    create_application: bool = False
    application_status: ApplicationStatus = "Saved"
    application_notes: str | None = None


class PlannerStepResponse(BaseModel):
    """Public execution log entry returned by the planner API."""

    node: str
    status: str
    duration_ms: int
    error_message: str | None = None


class PlannerRunResponse(BaseModel):
    """Planner workflow result returned to API callers."""

    status: Literal["SUCCESS", "REVISION_REQUIRED", "FAILED"]
    workflow_id: str
    generated_resume_id: str | None = None
    review_id: str | None = None
    application_id: str | None = None
    steps: list[PlannerStepResponse]
    errors: list[str] = Field(default_factory=list)


class PlannerService:
    """Orchestrates existing AgentHire services through a LangGraph workflow."""

    def run(
        self,
        database_session: Session,
        *,
        candidate_id: str,
        job_id: str,
        create_application: bool = False,
        application_status: ApplicationStatus = "Saved",
        application_notes: str | None = None,
    ) -> PlannerRunResponse:
        """Run the planner workflow for a selected candidate and job."""
        started_at_dt = datetime.now()
        started_at = started_at_dt.isoformat()
        workflow_id = str(uuid4())
        execution_service = PlannerExecutionService()
        execution_service.create_execution(
            database_session,
            workflow_id=workflow_id,
            candidate_id=candidate_id,
            job_id=job_id,
            started_at=started_at_dt,
        )
        initial_state: PlannerState = {
            "workflow_id": workflow_id,
            "candidate_id": candidate_id,
            "job_id": job_id,
            "candidate_profile": None,
            "job": None,
            "job_analysis": None,
            "ats_analysis": None,
            "resume_optimization": None,
            "resume_review": None,
            "generated_resume": None,
            "current_step": "Candidate",
            "execution_status": "RUNNING",
            "execution_log": [],
            "errors": [],
            "started_at": started_at,
            "completed_at": None,
        }

        final_state = initial_state
        try:
            for snapshot in planner_workflow.stream(
                initial_state,
                config={"configurable": {"db": database_session}},
                stream_mode="values",
            ):
                final_state = snapshot
                execution_service.update_from_state(database_session, state=final_state)
        except Exception as error:
            final_state = {
                **final_state,
                "execution_status": "FAILED",
                "errors": [*list(final_state.get("errors") or []), str(error)],
                "completed_at": datetime.now().isoformat(),
            }
            execution_service.update_from_state(database_session, state=final_state, force_complete=True)
            raise

        final_state["completed_at"] = datetime.now().isoformat()

        application_id = None
        if create_application and final_state.get("execution_status") == "SUCCESS":
            generated_resume = final_state.get("generated_resume") or {}
            generated_resume_id = _get_id(generated_resume)
            if generated_resume_id:
                application = ApplicationTrackerService().create(
                    database_session,
                    ApplicationCreate(
                        candidate_id=candidate_id,
                        job_id=job_id,
                        generated_resume_id=generated_resume_id,
                        application_status=application_status,
                        notes=application_notes,
                    ),
                )
                application_id = application.id

        execution_service.update_from_state(database_session, state=final_state, application_id=application_id)
        return self._to_response(final_state, application_id=application_id)

    @staticmethod
    def _to_response(state: PlannerState, *, application_id: str | None = None) -> PlannerRunResponse:
        status = state.get("execution_status") or "FAILED"
        generated_resume = state.get("generated_resume") or {}
        resume_review = state.get("resume_review") or {}

        return PlannerRunResponse(
            status=status,
            workflow_id=state["workflow_id"],
            generated_resume_id=_get_id(generated_resume),
            review_id=_get_id(resume_review),
            application_id=application_id,
            steps=[
                PlannerStepResponse(
                    node=entry["node"],
                    status=entry["status"],
                    duration_ms=entry["duration_ms"],
                    error_message=entry.get("error_message"),
                )
                for entry in state.get("execution_log", [])
            ],
            errors=list(state.get("errors") or []),
        )


def _get_id(value: dict[str, Any] | ExecutionStepLog) -> str | None:
    item_id = value.get("id")
    return str(item_id) if item_id else None
