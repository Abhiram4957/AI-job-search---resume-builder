"""Dashboard summary metrics API router."""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.application import Application
from app.models.ats_analysis import ATSAnalysis
from app.models.candidate_profile import CandidateProfile
from app.models.generated_resume import GeneratedResume
from app.models.job import Job
from app.models.planner_execution import PlannerExecution

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/summary")
def get_dashboard_summary(database_session: Session = Depends(get_db)) -> dict[str, Any]:
    """Return aggregated stats, chart distributions, and recent activities for the dashboard."""
    # 1. Total counts
    total_candidates = database_session.scalar(select(func.count(CandidateProfile.id))) or 0
    total_jobs = database_session.scalar(select(func.count(Job.id))) or 0
    generated_resumes = database_session.scalar(select(func.count(GeneratedResume.id))) or 0
    applications_count = database_session.scalar(select(func.count(Application.id))) or 0
    planner_executions = database_session.scalar(select(func.count(PlannerExecution.workflow_id))) or 0

    # 2. Charts: Applications by Status
    status_query = (
        select(Application.application_status, func.count(Application.id))
        .group_by(Application.application_status)
    )
    status_results = database_session.execute(status_query).all()
    applications_by_status = [
        {"status": status_name or "Unknown", "count": count} for status_name, count in status_results
    ]

    # 3. Charts: Applications over Time
    time_query = (
        select(func.strftime("%Y-%m-%d", Application.created_at), func.count(Application.id))
        .group_by(func.strftime("%Y-%m-%d", Application.created_at))
        .order_by(func.strftime("%Y-%m-%d", Application.created_at))
    )
    time_results = database_session.execute(time_query).all()
    applications_over_time = [
        {"date": date_str or "Today", "count": count} for date_str, count in time_results
    ]

    # 4. Charts: Planner Success vs Failure
    planner_query = (
        select(PlannerExecution.status, func.count(PlannerExecution.workflow_id))
        .group_by(PlannerExecution.status)
    )
    planner_results = database_session.execute(planner_query).all()
    planner_status = [
        {"status": p_status or "UNKNOWN", "count": count} for p_status, count in planner_results
    ]

    # 5. Charts: ATS Score Distribution
    ats_scores = list(database_session.scalars(select(ATSAnalysis.overall_score)).all())
    ats_distribution = [
        {"range": "0-60%", "count": sum(1 for s in ats_scores if s < 60)},
        {"range": "61-75%", "count": sum(1 for s in ats_scores if 60 <= s < 75)},
        {"range": "76-89%", "count": sum(1 for s in ats_scores if 75 <= s < 90)},
        {"range": "90-100%", "count": sum(1 for s in ats_scores if s >= 90)},
    ]

    # 6. Recent Activities
    recent_candidates_rows = database_session.scalars(
        select(CandidateProfile).order_by(CandidateProfile.created_at.desc()).limit(5)
    ).all()
    recent_candidates = [
        {
            "id": c.id,
            "full_name": c.full_name or "Candidate",
            "email": c.email,
            "primary_role": c.primary_role,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in recent_candidates_rows
    ]

    recent_jobs_rows = database_session.scalars(
        select(Job).order_by(Job.created_at.desc()).limit(5)
    ).all()
    recent_jobs = [
        {
            "id": j.id,
            "title": j.title,
            "company": j.company,
            "location": j.location,
            "source": j.source,
            "created_at": j.created_at.isoformat() if j.created_at else None,
        }
        for j in recent_jobs_rows
    ]

    recent_planner_rows = database_session.scalars(
        select(PlannerExecution).order_by(PlannerExecution.started_at.desc()).limit(5)
    ).all()
    recent_planner_executions = [
        {
            "workflow_id": p.workflow_id,
            "candidate_id": p.candidate_id,
            "job_id": p.job_id,
            "status": p.status,
            "started_at": p.started_at.isoformat() if p.started_at else None,
        }
        for p in recent_planner_rows
    ]

    recent_resumes_rows = database_session.scalars(
        select(GeneratedResume).order_by(GeneratedResume.created_at.desc()).limit(5)
    ).all()
    recent_generated_resumes = [
        {
            "id": r.id,
            "template_name": r.template_name,
            "docx_path": r.docx_path,
            "pdf_path": r.pdf_path,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in recent_resumes_rows
    ]

    return {
        "cards": {
            "total_candidates": total_candidates,
            "total_jobs": total_jobs,
            "generated_resumes": generated_resumes,
            "applications": applications_count,
            "planner_executions": planner_executions,
        },
        "charts": {
            "applications_by_status": applications_by_status,
            "applications_over_time": applications_over_time,
            "planner_status": planner_status,
            "ats_score_distribution": ats_distribution,
        },
        "recent_activity": {
            "candidates": recent_candidates,
            "jobs": recent_jobs,
            "planner_executions": recent_planner_executions,
            "generated_resumes": recent_generated_resumes,
        },
    }
