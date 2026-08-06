"""Smart application tracking API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.application import ApplicationAnalytics, ApplicationCreate, ApplicationRead, ApplicationUpdate
from app.services.application_tracker_service import (
    ApplicationNotFoundError,
    ApplicationTrackerService,
    ApplicationValidationError,
)


router = APIRouter(prefix="/api/v1/applications", tags=["applications"])
application_tracker_service = ApplicationTrackerService()


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    database_session: Session = Depends(get_db),
) -> ApplicationRead:
    """Create a tracked application linked to existing planner artifacts."""
    try:
        application = application_tracker_service.create(database_session, payload)
        return ApplicationRead.model_validate(application)
    except ApplicationValidationError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get("", response_model=list[ApplicationRead])
def list_applications(database_session: Session = Depends(get_db)) -> list[ApplicationRead]:
    """List all tracked applications."""
    return [
        ApplicationRead.model_validate(application)
        for application in application_tracker_service.list_all(database_session)
    ]


@router.get("/analytics", response_model=ApplicationAnalytics)
def get_application_analytics(database_session: Session = Depends(get_db)) -> ApplicationAnalytics:
    """Return aggregate application funnel metrics."""
    return application_tracker_service.analytics(database_session)


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: str,
    database_session: Session = Depends(get_db),
) -> ApplicationRead:
    """Return one tracked application."""
    try:
        return ApplicationRead.model_validate(
            application_tracker_service.get_by_id(database_session, application_id=application_id)
        )
    except ApplicationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: str,
    payload: ApplicationUpdate,
    database_session: Session = Depends(get_db),
) -> ApplicationRead:
    """Update status, notes, interview dates, follow-up dates, and linked artifacts."""
    try:
        application = application_tracker_service.update(
            database_session,
            application_id=application_id,
            payload=payload,
        )
        return ApplicationRead.model_validate(application)
    except ApplicationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ApplicationValidationError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    application_id: str,
    database_session: Session = Depends(get_db),
) -> None:
    """Delete one tracked application."""
    try:
        application_tracker_service.delete(database_session, application_id=application_id)
    except ApplicationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
