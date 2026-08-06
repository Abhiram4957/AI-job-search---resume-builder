"""Job-description analysis API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.job_analysis import JobAnalysis
from app.schemas.job_analysis import JDAnalysisExtraction, JobAnalysisRead
from app.services.jd_analysis_service import JDAnalysisError, JDAnalysisService, JobNotFoundError


router = APIRouter(prefix="/api/v1/jobs", tags=["job analysis"])
jd_analysis_service = JDAnalysisService()


def _to_response(analysis: JobAnalysis) -> JobAnalysisRead:
    extracted = JDAnalysisExtraction.model_validate(analysis.extracted_data)
    return JobAnalysisRead(
        id=analysis.id,
        job_id=analysis.job_id,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at,
        **extracted.model_dump(),
    )


@router.post("/{job_id}/analyze", response_model=JobAnalysisRead)
def analyze_job(
    job_id: str,
    force: bool = Query(default=False, description="Regenerate an existing analysis."),
    database_session: Session = Depends(get_db),
) -> JobAnalysisRead:
    """Analyze one stored job description with validated structured JSON output."""
    try:
        return _to_response(
            jd_analysis_service.analyze_job(database_session, job_id=job_id, force=force)
        )
    except JobNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JDAnalysisError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get("/{job_id}/analysis", response_model=JobAnalysisRead)
def get_job_analysis(
    job_id: str,
    database_session: Session = Depends(get_db),
) -> JobAnalysisRead:
    """Return a previously stored job-description analysis."""
    try:
        return _to_response(jd_analysis_service.get_analysis(database_session, job_id=job_id))
    except JobNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except JDAnalysisError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
