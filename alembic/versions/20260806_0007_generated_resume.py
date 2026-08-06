"""Create generated resumes table.

Revision ID: 20260806_0007
Revises: 20260806_0006
Create Date: 2026-08-06 00:00:06
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0007"
down_revision: str | None = "20260806_0006"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "generated_resumes",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("resume_optimization_id", sa.String(length=36), nullable=False),
        sa.Column("review_id", sa.String(length=36), nullable=False),
        sa.Column("docx_path", sa.String(length=500), nullable=False),
        sa.Column("pdf_path", sa.String(length=500), nullable=False),
        sa.Column("template_name", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["resume_optimization_id"], ["resume_optimizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["review_id"], ["resume_critic_reviews.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_generated_resumes_resume_optimization_id", "generated_resumes", ["resume_optimization_id"], unique=False)
    op.create_index("ix_generated_resumes_review_id", "generated_resumes", ["review_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_generated_resumes_review_id", table_name="generated_resumes")
    op.drop_index("ix_generated_resumes_resume_optimization_id", table_name="generated_resumes")
    op.drop_table("generated_resumes")
