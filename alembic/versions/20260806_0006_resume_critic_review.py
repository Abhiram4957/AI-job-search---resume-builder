"""Create resume critic reviews table.

Revision ID: 20260806_0006
Revises: 20260806_0005
Create Date: 2026-08-06 00:00:05
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0006"
down_revision: str | None = "20260806_0005"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "resume_critic_reviews",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("resume_optimization_id", sa.String(length=36), nullable=False),
        sa.Column("overall_status", sa.String(length=50), nullable=False),
        sa.Column("ats_score", sa.Integer(), nullable=False),
        sa.Column("grammar_score", sa.Integer(), nullable=False),
        sa.Column("readability_score", sa.Integer(), nullable=False),
        sa.Column("keyword_score", sa.Integer(), nullable=False),
        sa.Column("hallucination_score", sa.Integer(), nullable=False),
        sa.Column("missing_keywords", sa.JSON(), nullable=False),
        sa.Column("missing_skills", sa.JSON(), nullable=False),
        sa.Column("critic_comments", sa.JSON(), nullable=False),
        sa.Column("revision_requests", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["resume_optimization_id"], ["resume_optimizations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_resume_critic_reviews_resume_optimization_id", "resume_critic_reviews", ["resume_optimization_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_resume_critic_reviews_resume_optimization_id", table_name="resume_critic_reviews")
    op.drop_table("resume_critic_reviews")
