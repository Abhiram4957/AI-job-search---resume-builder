"""Create resume optimizations table.

Revision ID: 20260806_0005
Revises: 20260806_0004
Create Date: 2026-08-06 00:00:04
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0005"
down_revision: str | None = "20260806_0004"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "resume_optimizations",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("candidate_profile_id", sa.String(length=36), nullable=False),
        sa.Column("job_id", sa.String(length=36), nullable=False),
        sa.Column("ats_analysis_id", sa.String(length=36), nullable=False),
        sa.Column("optimized_summary", sa.Text(), nullable=False),
        sa.Column("optimized_skills", sa.JSON(), nullable=False),
        sa.Column("optimized_projects", sa.JSON(), nullable=False),
        sa.Column("optimized_experience", sa.JSON(), nullable=False),
        sa.Column("optimized_certifications", sa.JSON(), nullable=False),
        sa.Column("keyword_plan", sa.JSON(), nullable=False),
        sa.Column("optimization_notes", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["candidate_profile_id"], ["candidate_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["job_id"], ["jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["ats_analysis_id"], ["ats_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_resume_optimizations_candidate_profile_id", "resume_optimizations", ["candidate_profile_id"], unique=False)
    op.create_index("ix_resume_optimizations_job_id", "resume_optimizations", ["job_id"], unique=False)
    op.create_index("ix_resume_optimizations_ats_analysis_id", "resume_optimizations", ["ats_analysis_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_resume_optimizations_ats_analysis_id", table_name="resume_optimizations")
    op.drop_index("ix_resume_optimizations_job_id", table_name="resume_optimizations")
    op.drop_index("ix_resume_optimizations_candidate_profile_id", table_name="resume_optimizations")
    op.drop_table("resume_optimizations")
