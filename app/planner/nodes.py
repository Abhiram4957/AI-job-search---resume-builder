"""LangGraph nodes representing each service step."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

import pydantic
from sqlalchemy.orm import Session

from app.models.candidate_profile import CandidateProfile
from app.models.job import Job
from app.planner.state import PlannerState, ExecutionStepLog
from app.schemas.candidate_profile import CandidateProfileRead
from app.schemas.job import JobRead
from app.schemas.job_analysis import JobAnalysisRead
from app.schemas.ats_analysis import ATSAnalysisRead
from app.schemas.resume_optimization import ResumeOptimizationRead
from app.schemas.resume_critic import ResumeCriticReviewRead
from app.schemas.generated_resume import GeneratedResumeRead

from app.services.jd_analysis_service import JDAnalysisService
from app.services.ats_analysis_service import ATSAnalysisService
from app.services.resume_optimization_service import ResumeOptimizationService
from app.services.resume_critic_service import ResumeCriticService
from app.services.resume_generator_service import ResumeGeneratorService


class PlannerNodeExecutionError(Exception):
    """Carries node execution logs back into the workflow state."""

    def __init__(self, message: str, *, execution_log: list[ExecutionStepLog], errors: list[str]) -> None:
        super().__init__(message)
        self.execution_log = execution_log
        self.errors = errors


# ---------------------------------------------------------------------------
# Timing & Retry Helper
# ---------------------------------------------------------------------------

def execute_with_timing_and_retry(
    state: PlannerState,
    node_name: str,
    func: Callable[..., Any],
    *args,
    **kwargs
) -> tuple[Any, dict[str, Any]]:
    """Execute a service function, logging each attempt and retrying transient failures."""
    max_retries = 2
    attempts = 0

    logs = list(state.get("execution_log") or [])
    errors = list(state.get("errors") or [])

    while True:
        start_time = datetime.now()
        start_iso = start_time.isoformat()

        try:
            result = func(*args, **kwargs)

            end_time = datetime.now()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)

            log_entry: ExecutionStepLog = {
                "node": node_name,
                "status": "SUCCESS",
                "start_time": start_iso,
                "end_time": end_time.isoformat(),
                "duration_ms": duration_ms,
                "error_message": None,
            }
            logs.append(log_entry)

            return result, {"execution_log": logs, "errors": errors}

        except Exception as error:
            end_time = datetime.now()
            duration_ms = int((end_time - start_time).total_seconds() * 1000)
            error_msg = str(error)

            error_class_name = error.__class__.__name__
            is_validation = (
                isinstance(error, pydantic.ValidationError)
                or type(error) in {ValueError, KeyError, TypeError}
                or error_class_name in {
                "CandidateNotFoundError",
                "JobNotFoundError",
                "JobAnalysisNotFoundError",
                "ATSAnalysisNotFoundError",
                "ResumeOptimizationNotFoundError",
                "ResumeCriticReviewNotFoundError",
                "GeneratedResumeNotFoundError",
                "ReviewStatusConflictError",
                "ResumeUploadError",
            }
            )

            if is_validation or attempts >= max_retries:
                log_entry = {
                    "node": node_name,
                    "status": "FAILURE",
                    "start_time": start_iso,
                    "end_time": end_time.isoformat(),
                    "duration_ms": duration_ms,
                    "error_message": error_msg,
                }
                logs.append(log_entry)
                errors.append(f"[{node_name}] {error_msg}")
                raise PlannerNodeExecutionError(error_msg, execution_log=logs, errors=errors) from error

            attempts += 1
            log_entry = {
                "node": node_name,
                "status": f"RETRY_{attempts}",
                "start_time": start_iso,
                "end_time": end_time.isoformat(),
                "duration_ms": duration_ms,
                "error_message": f"Transient error: {error_msg}. Retrying...",
            }
            logs.append(log_entry)


def _failed_update(error: PlannerNodeExecutionError, db: Session | None = None) -> dict[str, Any]:
    if db is not None:
        try:
            db.rollback()
        except Exception:
            pass
    return {
        "current_step": "End",
        "execution_status": "FAILED",
        "execution_log": error.execution_log,
        "errors": error.errors,
    }


# ---------------------------------------------------------------------------
# LangGraph Node Functions
# ---------------------------------------------------------------------------

def CandidateNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: Fetch Candidate Profile and Job, verifying their existence."""
    db: Session = config["configurable"]["db"]
    candidate_id = state["candidate_id"]
    job_id = state["job_id"]

    def _fetch_entities():
        candidate = db.get(CandidateProfile, candidate_id)
        if candidate is None:
            raise ValueError(f"Candidate profile not found: {candidate_id}")
        job = db.get(Job, job_id)
        if job is None:
            raise ValueError(f"Job listing not found: {job_id}")
        return candidate, job

    try:
        (candidate, job), logs_state = execute_with_timing_and_retry(state, "Candidate", _fetch_entities)
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    return {
        "candidate_profile": CandidateProfileRead.model_validate(candidate).model_dump(mode="json"),
        "job": JobRead.model_validate(job).model_dump(mode="json"),
        "current_step": "JDAnalysis",
        **logs_state,
    }


def JobAnalysisNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: JD Analysis."""
    db: Session = config["configurable"]["db"]
    job_id = state["job_id"]

    service = JDAnalysisService()
    try:
        analysis, logs_state = execute_with_timing_and_retry(
            state, "JDAnalysis", service.analyze_job, db, job_id=job_id
        )
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    return {
        "job_analysis": JobAnalysisRead.model_validate(analysis).model_dump(mode="json"),
        "current_step": "ATSAnalysis",
        **logs_state,
    }


def ATSNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: ATS Analysis."""
    db: Session = config["configurable"]["db"]
    job_id = state["job_id"]
    candidate_id = state["candidate_id"]

    service = ATSAnalysisService()
    try:
        analysis, logs_state = execute_with_timing_and_retry(
            state, "ATSAnalysis", service.run_analysis, db, job_id=job_id, candidate_id=candidate_id
        )
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    return {
        "ats_analysis": ATSAnalysisRead.model_validate(analysis).model_dump(mode="json"),
        "current_step": "ResumeOptimization",
        **logs_state,
    }


def ResumeOptimizationNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: Resume Optimization."""
    db: Session = config["configurable"]["db"]
    job_id = state["job_id"]
    candidate_id = state["candidate_id"]

    service = ResumeOptimizationService()
    try:
        opt, logs_state = execute_with_timing_and_retry(
            state, "ResumeOptimization", service.optimize, db, job_id=job_id, candidate_id=candidate_id
        )
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    return {
        "resume_optimization": ResumeOptimizationRead.model_validate(opt).model_dump(mode="json"),
        "current_step": "ResumeCritic",
        **logs_state,
    }


def ResumeCriticNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: Resume Critic Review."""
    db: Session = config["configurable"]["db"]
    opt_id = state["resume_optimization"]["id"]

    service = ResumeCriticService()
    try:
        review, logs_state = execute_with_timing_and_retry(
            state, "ResumeCritic", service.review_optimization, db, resume_optimization_id=opt_id
        )
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    review_dump = ResumeCriticReviewRead.model_validate(review).model_dump(mode="json")
    status = review_dump["overall_status"]

    return {
        "resume_review": review_dump,
        "current_step": "ResumeGenerator" if status == "PASS" else "End",
        "execution_status": "SUCCESS" if status == "PASS" else "REVISION_REQUIRED",
        **logs_state,
    }


def ResumeGeneratorNode(state: PlannerState, config: dict[str, Any]) -> dict[str, Any]:
    """Node: Resume Generator (only runs if critic passes)."""
    db: Session = config["configurable"]["db"]
    opt_id = state["resume_optimization"]["id"]

    service = ResumeGeneratorService()
    try:
        generated, logs_state = execute_with_timing_and_retry(
            state, "ResumeGenerator", service.generate, db, resume_optimization_id=opt_id, template_name="modern"
        )
    except PlannerNodeExecutionError as error:
        return _failed_update(error, db)

    return {
        "generated_resume": GeneratedResumeRead.model_validate(generated).model_dump(mode="json"),
        "current_step": "End",
        "execution_status": "SUCCESS",
        **logs_state,
    }


candidate_node = CandidateNode
jd_analysis_node = JobAnalysisNode
ats_node = ATSNode
resume_optimization_node = ResumeOptimizationNode
resume_critic_node = ResumeCriticNode
resume_generator_node = ResumeGeneratorNode
