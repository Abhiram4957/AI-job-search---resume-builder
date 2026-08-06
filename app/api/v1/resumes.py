"""Resume upload and candidate-profile API endpoints."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.candidate_profile import CandidateProfile
from app.schemas.candidate_profile import CandidateProfileRead
from app.services.resume_service import ResumeService, ResumeUploadError


router = APIRouter(prefix="/api/v1", tags=["resumes"])
resume_service = ResumeService()
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/resumes/upload",
    response_model=CandidateProfileRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    resume: UploadFile = File(..., description="A text-based PDF resume up to 10 MB."),
    database_session: Session = Depends(get_db),
) -> CandidateProfile:
    """Store a PDF resume and return its deterministically extracted profile."""
    if resume.size and resume.size > MAX_FILE_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file exceeds 10 MB limit.")
    if resume.filename and not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are permitted.")

    content = await resume.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file exceeds 10 MB limit.")

    try:
        return resume_service.create_candidate_profile(
            database_session,
            filename=resume.filename,
            content_type=resume.content_type,
            content=content,
        )
    except ResumeUploadError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    finally:
        await resume.close()


@router.get("/candidates", response_model=list[CandidateProfileRead])
def list_candidate_profiles(database_session: Session = Depends(get_db)) -> list[CandidateProfile]:
    """Return all candidate profiles."""
    from sqlalchemy import select
    return list(database_session.scalars(select(CandidateProfile).order_by(CandidateProfile.created_at.desc())).all())


@router.get("/candidate-profile/{candidate_profile_id}", response_model=CandidateProfileRead)
def get_candidate_profile(
    candidate_profile_id: str,
    database_session: Session = Depends(get_db),
) -> CandidateProfile:
    """Return one candidate profile and all stored deterministic extraction data."""
    profile = database_session.get(CandidateProfile, candidate_profile_id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate profile not found.")
    return profile
