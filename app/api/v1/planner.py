"""Planner Agent API endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.planner.planner_service import PlannerRunRequest, PlannerRunResponse, PlannerService
from app.schemas.planner_execution import PlannerExecutionRead
from app.services.planner_execution_service import PlannerExecutionNotFoundError, PlannerExecutionService


router = APIRouter(prefix="/api/v1/planner", tags=["planner"])
planner_service = PlannerService()
planner_execution_service = PlannerExecutionService()


@router.post("/run", response_model=PlannerRunResponse, status_code=status.HTTP_200_OK)
def run_planner(
    request: PlannerRunRequest,
    database_session: Session = Depends(get_db),
) -> PlannerRunResponse:
    """Run the LangGraph Planner Agent for a selected candidate and job."""
    response = planner_service.run(
        database_session,
        candidate_id=request.candidate_id,
        job_id=request.job_id,
        create_application=request.create_application,
        application_status=request.application_status,
        application_notes=request.application_notes,
    )
    if response.status == "FAILED":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=response.model_dump(mode="json"),
        )
    return response


@router.get("/executions", response_model=list[PlannerExecutionRead])
def list_planner_executions(database_session: Session = Depends(get_db)) -> list[PlannerExecutionRead]:
    """List persisted Planner workflow executions."""
    return [
        PlannerExecutionRead.model_validate(execution)
        for execution in planner_execution_service.list_executions(database_session)
    ]


@router.get("/executions/{workflow_id}", response_model=PlannerExecutionRead)
def get_planner_execution(
    workflow_id: str,
    database_session: Session = Depends(get_db),
) -> PlannerExecutionRead:
    """Return one persisted Planner workflow execution with step history."""
    try:
        return PlannerExecutionRead.model_validate(
            planner_execution_service.get_by_workflow_id(database_session, workflow_id=workflow_id)
        )
    except PlannerExecutionNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
