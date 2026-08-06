"""Create ATS analysis table.

Revision ID: 20260806_0004
Revises: 20260806_0003
Create Date: 2026-08-06 00:00:03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0004"
down_revision: str | None = "20260806_0003"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ats_analyses",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("candidate_profile_id", sa.String(length=36), nullable=False),
        sa.Column("job_analysis_id", sa.String(length=36), nullable=False),
        sa.Column("overall_score", sa.Integer(), nullable=False),
        sa.Column("skill_match", sa.Integer(), nullable=False),
        sa.Column("keyword_match", sa.Integer(), nullable=False),
        sa.Column("education_match", sa.Integer(), nullable=False),
        sa.Column("experience_match", sa.Integer(), nullable=False),
        sa.Column("matching_skills", sa.JSON(), nullable=False),
        sa.Column("missing_skills", sa.JSON(), nullable=False),
        sa.Column("missing_technologies", sa.JSON(), nullable=False),
        sa.Column("strengths", sa.JSON(), nullable=False),
        sa.Column("weaknesses", sa.JSON(), nullable=False),
        sa.Column("suggestions", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["candidate_profile_id"], ["candidate_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["job_analysis_id"], ["job_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("candidate_profile_id", "job_analysis_id"),
    )
    op.create_index("ix_ats_analyses_candidate_profile_id", "ats_analyses", ["candidate_profile_id"], unique=False)
    op.create_index("ix_ats_analyses_job_analysis_id", "ats_analyses", ["job_analysis_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_ats_analyses_job_analysis_id", table_name="ats_analyses")
    op.drop_index("ix_ats_analyses_candidate_profile_id", table_name="ats_analyses")
    op.drop_table("ats_analyses")
