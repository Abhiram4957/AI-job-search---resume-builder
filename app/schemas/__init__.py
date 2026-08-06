"""Pydantic schemas for the AgentHire backend domain models."""

from app.schemas.application import ApplicationCreate, ApplicationRead
from app.schemas.ats_analysis import ATSAnalysisRead, ATSNarrative
from app.schemas.candidate_profile import CandidateProfileCreate, CandidateProfileRead
from app.schemas.job import JobCreate, JobRead, JobSearchRequest, JobSearchResponse
from app.schemas.job_analysis import JDAnalysisExtraction, JobAnalysisRead
from app.schemas.resume_version import ResumeVersionCreate, ResumeVersionRead
from app.schemas.resume_optimization import ResumeOptimizationRead
from app.schemas.resume_critic import ResumeCriticReviewRead
from app.schemas.generated_resume import GeneratedResumeRead

__all__ = [
    "ApplicationCreate",
    "ApplicationRead",
    "ATSAnalysisRead",
    "ATSNarrative",
    "CandidateProfileCreate",
    "CandidateProfileRead",
    "JobCreate",
    "JobRead",
    "JobSearchRequest",
    "JobSearchResponse",
    "JDAnalysisExtraction",
    "JobAnalysisRead",
    "ResumeVersionCreate",
    "ResumeVersionRead",
    "ResumeOptimizationRead",
    "ResumeCriticReviewRead",
    "GeneratedResumeRead",
]
