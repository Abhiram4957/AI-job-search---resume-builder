"""FastAPI application entry point for the AgentHire backend foundation."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.db.session import initialize_database
from app.api.v1.ats_analysis import router as ats_analysis_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.job_analysis import router as job_analysis_router
from app.api.v1.resumes import router as resumes_router
from app.api.v1.resume_optimization import router as resume_optimization_router
from app.api.v1.resume_critic import router as resume_critic_router
from app.api.v1.resume_generator import router as resume_generator_router
from app.api.v1.planner import router as planner_router
from app.api.v1.applications import router as applications_router
from app.api.v1.dashboard import router as dashboard_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize logging and database when the service starts."""
    setup_logging()
    initialize_database()
    yield


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Backend foundation for the AgentHire career assistant.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resumes_router)
app.include_router(jobs_router)
app.include_router(job_analysis_router)
app.include_router(ats_analysis_router)
app.include_router(resume_optimization_router)
app.include_router(resume_critic_router)
app.include_router(resume_generator_router)
app.include_router(planner_router)
app.include_router(applications_router)
app.include_router(dashboard_router)


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    """Return basic service metadata."""
    return {"name": settings.app_name, "version": settings.app_version, "docs": "/docs"}


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Report whether the backend service is running."""
    return {"status": "ok"}
