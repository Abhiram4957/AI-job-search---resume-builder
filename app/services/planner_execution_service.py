"""Persistence service for Planner workflow execution history."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.planner_execution import PlannerExecution, PlannerStepExecution
from app.planner.state import ExecutionStepLog, PlannerState


class PlannerExecutionNotFoundError(ValueError):
    """Raised when a planner execution record does not exist."""


class PlannerExecutionService:
    """Persists and retrieves Planner workflow execution history."""

    @staticmethod
    def create_execution(
        database_session: Session,
        *,
        workflow_id: str,
        candidate_id: str,
        job_id: str,
        started_at: datetime,
    ) -> PlannerExecution:
        execution = PlannerExecution(
            workflow_id=workflow_id,
            candidate_id=candidate_id,
            job_id=job_id,
            status="RUNNING",
            started_at=started_at,
        )
        database_session.add(execution)
        database_session.commit()
        database_session.refresh(execution)
        return execution

    def update_from_state(
        self,
        database_session: Session,
        *,
        state: PlannerState,
        application_id: str | None = None,
        force_complete: bool = False,
    ) -> PlannerExecution:
        execution = self.get_by_workflow_id(database_session, workflow_id=state["workflow_id"])
        started_at = _parse_datetime(state["started_at"])
        completed_at = _parse_datetime(state.get("completed_at"))
        generated_resume = state.get("generated_resume") or {}
        errors = list(state.get("errors") or [])

        execution.status = state.get("execution_status") or "FAILED"
        if execution.status == "RUNNING" and force_complete:
            execution.status = "FAILED"
        execution.completed_at = completed_at
        execution.duration_ms = _duration_ms(started_at, completed_at)
        execution.generated_resume_id = _get_id(generated_resume)
        execution.application_id = application_id
        execution.error_message = "; ".join(errors) if errors else None

        self._upsert_steps(database_session, workflow_id=execution.workflow_id, logs=state.get("execution_log", []))
        database_session.commit()
        database_session.refresh(execution)
        return execution

    @staticmethod
    def list_executions(database_session: Session) -> list[PlannerExecution]:
        return list(
            database_session.scalars(
                select(PlannerExecution)
                .options(selectinload(PlannerExecution.steps))
                .order_by(PlannerExecution.started_at.desc())
            ).all()
        )

    @staticmethod
    def get_by_workflow_id(database_session: Session, *, workflow_id: str) -> PlannerExecution:
        execution = database_session.scalar(
            select(PlannerExecution)
            .options(selectinload(PlannerExecution.steps))
            .where(PlannerExecution.workflow_id == workflow_id)
        )
        if execution is None:
            raise PlannerExecutionNotFoundError("Planner execution not found.")
        return execution

    @staticmethod
    def _upsert_steps(
        database_session: Session,
        *,
        workflow_id: str,
        logs: list[ExecutionStepLog],
    ) -> None:
        grouped: dict[str, list[ExecutionStepLog]] = defaultdict(list)
        for entry in logs:
            grouped[entry["node"]].append(entry)

        existing_steps = {
            step.node_name: step
            for step in database_session.scalars(
                select(PlannerStepExecution).where(PlannerStepExecution.workflow_id == workflow_id)
            ).all()
        }

        for node_name, entries in grouped.items():
            first_started_at = _parse_datetime(entries[0]["start_time"])
            last_completed_at = _parse_datetime(entries[-1]["end_time"])
            retry_count = sum(1 for entry in entries if entry["status"].startswith("RETRY"))
            final_entry = entries[-1]
            duration_ms = sum(int(entry.get("duration_ms") or 0) for entry in entries)

            step = existing_steps.get(node_name)
            if step is None:
                step = PlannerStepExecution(workflow_id=workflow_id, node_name=node_name)
                database_session.add(step)

            step.status = _normalise_step_status(final_entry["status"])
            step.started_at = first_started_at
            step.completed_at = last_completed_at
            step.duration_ms = duration_ms
            step.retry_count = retry_count
            step.error_message = final_entry.get("error_message")


def _normalise_step_status(status: str) -> str:
    return "RETRY" if status.startswith("RETRY") else status


def _parse_datetime(value: str | datetime | None) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)


def _duration_ms(started_at: datetime | None, completed_at: datetime | None) -> int | None:
    if started_at is None or completed_at is None:
        return None
    return int((completed_at - started_at).total_seconds() * 1000)


def _get_id(value: dict[str, Any]) -> str | None:
    item_id = value.get("id")
    return str(item_id) if item_id else None
