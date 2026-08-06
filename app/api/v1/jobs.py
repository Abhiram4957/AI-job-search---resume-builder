"""Job discovery and retrieval API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.job import Job
from app.schemas.job import JobRead, JobSearchRequest, JobSearchResponse
from app.services.job_service import JobService


router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])
job_service = JobService()


@router.post("/search", response_model=JobSearchResponse, status_code=status.HTTP_200_OK)
def search_jobs(
    request: JobSearchRequest,
    database_session: Session = Depends(get_db),
) -> JobSearchResponse:
    """Run the existing job scrapers and store newly discovered jobs."""
    result = job_service.search_and_store(
        database_session,
        keywords=request.keywords,
        location=request.location,
        max_jobs=request.max_jobs,
    )
    return JobSearchResponse(
        jobs_found=result.jobs_found,
        new_jobs=result.new_jobs,
        duplicates=result.duplicates,
    )


@router.get("", response_model=list[JobRead])
def list_jobs(database_session: Session = Depends(get_db)) -> list[Job]:
    """Return all stored jobs, newest first."""
    return list(database_session.scalars(select(Job).order_by(Job.created_at.desc())).all())


@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: str, database_session: Session = Depends(get_db)) -> Job:
    """Return one stored job by identifier."""
    job = database_session.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    return job
