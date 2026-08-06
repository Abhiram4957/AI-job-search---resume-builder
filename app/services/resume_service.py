"""Resume upload persistence and candidate profile creation service."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT
from app.models.candidate_profile import CandidateProfile
from app.resumes.parser import ResumeParseError, extract_candidate_profile


MAX_RESUME_SIZE_BYTES = 10 * 1024 * 1024
UPLOAD_DIRECTORY = PROJECT_ROOT / "data" / "uploads" / "resumes"


class ResumeUploadError(ValueError):
    """Raised when an uploaded resume fails validation or extraction."""


class ResumeService:
    """Creates stored candidate profiles from uploaded PDF resumes."""

    def create_candidate_profile(
        self,
        database_session: Session,
        *,
        filename: str | None,
        content_type: str | None,
        content: bytes,
    ) -> CandidateProfile:
        """Validate, store, extract, and persist one uploaded PDF resume."""
        self._validate_upload(filename, content_type, content)
        stored_path = self._store_pdf(content)

        try:
            extracted = extract_candidate_profile(stored_path)
        except ResumeParseError as error:
            stored_path.unlink(missing_ok=True)
            raise ResumeUploadError(str(error)) from error

        profile = CandidateProfile(
            full_name=extracted.full_name,
            email=extracted.email,
            phone=extracted.phone,
            resume_file_path=str(stored_path.relative_to(PROJECT_ROOT)),
            raw_resume_text=extracted.raw_text,
            education=extracted.education,
            skills=extracted.skills,
            experience=extracted.experience,
            projects=extracted.projects,
            certifications=extracted.certifications,
            achievements=extracted.achievements,
            links=extracted.links,
        )
        database_session.add(profile)
        database_session.commit()
        database_session.refresh(profile)
        return profile

    @staticmethod
    def _validate_upload(filename: str | None, content_type: str | None, content: bytes) -> None:
        if not filename or not filename.lower().endswith(".pdf"):
            raise ResumeUploadError("Resume upload must use a .pdf filename.")
        if content_type and content_type.lower() not in {"application/pdf", "application/x-pdf"}:
            raise ResumeUploadError("Resume upload must have PDF content type.")
        if not content:
            raise ResumeUploadError("Uploaded resume is empty.")
        if len(content) > MAX_RESUME_SIZE_BYTES:
            raise ResumeUploadError("Uploaded resume exceeds the 10 MB size limit.")
        if not content.lstrip().startswith(b"%PDF-"):
            raise ResumeUploadError("Uploaded file is not a valid PDF.")

    @staticmethod
    def _store_pdf(content: bytes) -> Path:
        UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
        destination = UPLOAD_DIRECTORY / f"{uuid4()}.pdf"
        destination.write_bytes(content)
        return destination
