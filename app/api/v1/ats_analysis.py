"""ATS compatibility analysis API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.ats_analysis import ATSAnalysisRead
from app.services.ats_analysis_service import (
    ATSAnalysisError,
    ATSAnalysisNotFoundError,
    ATSAnalysisService,
    CandidateNotFoundError,
    JobAnalysisNotFoundError,
    JobNotFoundError,
)


router = APIRouter(tags=["ats analysis"])
ats_service = ATSAnalysisService()


@router.post(
    "/api/v1/jobs/{job_id}/ats-analysis",
    response_model=ATSAnalysisRead,
    status_code=status.HTTP_201_CREATED,
)
def create_ats_analysis(
    job_id: str,
    candidate_id: str = Query(..., description="Candidate profile ID to compare."),
    force: bool = Query(default=False, description="Force re-analysis if one already exists."),
    database_session: Session = Depends(get_db),
) -> ATSAnalysisRead:
    """Compare a candidate profile against an analyzed job and produce an ATS report."""
    try:
        analysis = ats_service.run_analysis(
            database_session,
            job_id=job_id,
            candidate_id=candidate_id,
            force=force,
        )
        return ATSAnalysisRead.model_validate(analysis)
    except CandidateNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JobNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JobAnalysisNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except ATSAnalysisError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get(
    "/api/v1/ats-analysis/{analysis_id}",
    response_model=ATSAnalysisRead,
)
def get_ats_analysis(
    analysis_id: str,
    database_session: Session = Depends(get_db),
) -> ATSAnalysisRead:
    """Return a previously stored ATS compatibility report by ID."""
    try:
        analysis = ats_service.get_analysis_by_id(database_session, analysis_id=analysis_id)
        return ATSAnalysisRead.model_validate(analysis)
    except ATSAnalysisNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
