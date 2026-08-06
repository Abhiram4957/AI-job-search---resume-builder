"""Resume Critic review API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.resume_critic import ResumeCriticReviewRead
from app.services.resume_critic_service import (
    ResumeCriticError,
    ResumeCriticReviewNotFoundError,
    ResumeCriticService,
    ResumeOptimizationNotFoundError,
)


router = APIRouter(tags=["resume critic"])
critic_service = ResumeCriticService()


@router.post(
    "/api/v1/resume-optimizations/{optimization_id}/review",
    response_model=ResumeCriticReviewRead,
    status_code=status.HTTP_201_CREATED,
)
def create_critic_review(
    optimization_id: str,
    force: bool = Query(default=False, description="Force a new review critique."),
    database_session: Session = Depends(get_db),
) -> ResumeCriticReviewRead:
    """Evaluate an optimized resume representation and return independent quality feedback."""
    try:
        review = critic_service.review_optimization(
            database_session,
            resume_optimization_id=optimization_id,
            force=force,
        )
        return ResumeCriticReviewRead.model_validate(review)
    except ResumeOptimizationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ResumeCriticError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get(
    "/api/v1/resume-reviews/{review_id}",
    response_model=ResumeCriticReviewRead,
)
def get_critic_review(
    review_id: str,
    database_session: Session = Depends(get_db),
) -> ResumeCriticReviewRead:
    """Return a previously stored resume critic review by ID."""
    try:
        review = critic_service.get_review_by_id(database_session, review_id=review_id)
        return ResumeCriticReviewRead.model_validate(review)
    except ResumeCriticReviewNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
