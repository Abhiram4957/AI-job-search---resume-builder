"""Resume Generator API endpoints."""

from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT
from app.db.session import get_db
from app.schemas.generated_resume import GeneratedResumeRead, ResumeGenerateRequest
from app.services.resume_generator_service import (
    GeneratedResumeNotFoundError,
    ResumeGenerationError,
    ResumeOptimizationNotFoundError,
    ResumeCriticReviewNotFoundError,
    ReviewStatusConflictError,
    ResumeGeneratorService,
)


router = APIRouter(tags=["resume generator"])
generator_service = ResumeGeneratorService()


@router.post(
    "/api/v1/resume-optimizations/{optimization_id}/generate",
    response_model=GeneratedResumeRead,
    status_code=status.HTTP_201_CREATED,
)
def generate_resume_files(
    optimization_id: str,
    payload: ResumeGenerateRequest,
    force: bool = Query(default=False, description="Force re-generation of files."),
    database_session: Session = Depends(get_db),
) -> GeneratedResumeRead:
    """Compile optimized resume data into DOCX and PDF documents using the chosen template style."""
    try:
        generated = generator_service.generate(
            database_session,
            resume_optimization_id=optimization_id,
            template_name=payload.template,
            force=force,
        )
        return GeneratedResumeRead.model_validate(generated)
    except ResumeOptimizationNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except ResumeCriticReviewNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    except ReviewStatusConflictError as error:
        # Conflict is HTTP 409
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    except ResumeGenerationError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error


@router.get(
    "/api/v1/generated-resumes/{generated_resume_id}",
    response_model=GeneratedResumeRead,
)
def get_generated_resume_metadata(
    generated_resume_id: str,
    database_session: Session = Depends(get_db),
) -> GeneratedResumeRead:
    """Return file pathways and template information for a generated resume."""
    try:
        generated = generator_service.get_by_id(database_session, generated_resume_id=generated_resume_id)
        return GeneratedResumeRead.model_validate(generated)
    except GeneratedResumeNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.get(
    "/api/v1/generated-resumes/{generated_resume_id}/download/docx",
    response_class=FileResponse,
)
def download_resume_docx(
    generated_resume_id: str,
    database_session: Session = Depends(get_db),
) -> FileResponse:
    """Download the DOCX format of the generated resume."""
    try:
        generated = generator_service.get_by_id(database_session, generated_resume_id=generated_resume_id)
        file_path = PROJECT_ROOT / generated.docx_path
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume DOCX file not found on disk.",
            )
        return FileResponse(
            path=file_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=f"resume_{generated_resume_id}.docx",
        )
    except GeneratedResumeNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.get(
    "/api/v1/generated-resumes/{generated_resume_id}/download/pdf",
    response_class=FileResponse,
)
def download_resume_pdf(
    generated_resume_id: str,
    database_session: Session = Depends(get_db),
) -> FileResponse:
    """Download the PDF format of the generated resume."""
    try:
        generated = generator_service.get_by_id(database_session, generated_resume_id=generated_resume_id)
        file_path = PROJECT_ROOT / generated.pdf_path
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume PDF file not found on disk.",
            )
        return FileResponse(
            path=file_path,
            media_type="application/pdf",
            filename=f"resume_{generated_resume_id}.pdf",
        )
    except GeneratedResumeNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
