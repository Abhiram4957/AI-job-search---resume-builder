"""Resume optimization API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.resume_optimization import ResumeOptimizationRead
from app.services.resume_optimization_service import (
    ATSAnalysisNotFoundError,
    CandidateNotFoundError,
    JobAnalysisNotFoundError,
    JobNotFoundError,
    ResumeOptimizationError,
    ResumeOptimizationNotFoundError,
    ResumeOptimizationService,
)


router = APIRouter(tags=["resume optimization"])
optimization_service = ResumeOptimizationService()


@router.post(
    "/api/v1/jobs/{job_id}/optimize-resume",
    response_model=ResumeOptimizationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_resume_optimization(
    job_id: str,
    candidate_id: str = Query(..., description="Candidate profile ID to optimize for."),
    force: bool = Query(default=False, description="Force re-optimization if one already exists."),
    database_session: Session = Depends(get_db),
) -> ResumeOptimizationRead:
    """Generate an optimized resume representation for a candidate against a job."""
    try:
        optimization = optimization_service.optimize(
            database_session,
            job_id=job_id,
            candidate_id=candidate_id,
            force=force,
        )
        return ResumeOptimizationRead.model_validate(optimization)
    except CandidateNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JobNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JobAnalysisNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except ATSAnalysisNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except ResumeOptimizationError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get(
    "/api/v1/resume-optimizations/{optimization_id}",
    response_model=ResumeOptimizationRead,
)
def get_resume_optimization(
    optimization_id: str,
    database_session: Session = Depends(get_db),
) -> ResumeOptimizationRead:
    """Return a previously stored resume optimization by ID."""
    try:
        optimization = optimization_service.get_by_id(database_session, optimization_id=optimization_id)
        return ResumeOptimizationRead.model_validate(optimization)
    except ResumeOptimizationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
