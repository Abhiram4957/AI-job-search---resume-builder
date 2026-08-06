"""Enhance applications for smart tracking.

Revision ID: 20260806_0008
Revises: 20260806_0007
Create Date: 2026-08-06 00:08:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0008"
down_revision: str | None = "20260806_0007"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("applications") as batch_op:
        batch_op.add_column(sa.Column("generated_resume_id", sa.String(length=36), nullable=True))
        batch_op.add_column(sa.Column("ats_analysis_id", sa.String(length=36), nullable=True))
        batch_op.add_column(sa.Column("resume_optimization_id", sa.String(length=36), nullable=True))
        batch_op.add_column(sa.Column("resume_review_id", sa.String(length=36), nullable=True))
        batch_op.add_column(sa.Column("application_status", sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column("application_date", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("resume_version", sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column("notes", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("recruiter_name", sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column("recruiter_email", sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column("interview_date", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("follow_up_date", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("rejection_reason", sa.Text(), nullable=True))

    op.execute("UPDATE applications SET application_status = COALESCE(status, 'Saved')")
    op.execute("UPDATE applications SET application_date = applied_at")

    with op.batch_alter_table("applications") as batch_op:
        batch_op.alter_column("application_status", nullable=False)
        batch_op.create_index("ix_applications_generated_resume_id", ["generated_resume_id"], unique=False)
        batch_op.create_index("ix_applications_ats_analysis_id", ["ats_analysis_id"], unique=False)
        batch_op.create_index(
            "ix_applications_resume_optimization_id",
            ["resume_optimization_id"],
            unique=False,
        )
        batch_op.create_index("ix_applications_resume_review_id", ["resume_review_id"], unique=False)
        batch_op.create_foreign_key(
            "fk_applications_generated_resume_id",
            "generated_resumes",
            ["generated_resume_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            "fk_applications_ats_analysis_id",
            "ats_analyses",
            ["ats_analysis_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            "fk_applications_resume_optimization_id",
            "resume_optimizations",
            ["resume_optimization_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            "fk_applications_resume_review_id",
            "resume_critic_reviews",
            ["resume_review_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    with op.batch_alter_table("applications") as batch_op:
        batch_op.drop_constraint("fk_applications_resume_review_id", type_="foreignkey")
        batch_op.drop_constraint("fk_applications_resume_optimization_id", type_="foreignkey")
        batch_op.drop_constraint("fk_applications_ats_analysis_id", type_="foreignkey")
        batch_op.drop_constraint("fk_applications_generated_resume_id", type_="foreignkey")
        batch_op.drop_index("ix_applications_resume_review_id")
        batch_op.drop_index("ix_applications_resume_optimization_id")
        batch_op.drop_index("ix_applications_ats_analysis_id")
        batch_op.drop_index("ix_applications_generated_resume_id")
        batch_op.drop_column("rejection_reason")
        batch_op.drop_column("follow_up_date")
        batch_op.drop_column("interview_date")
        batch_op.drop_column("recruiter_email")
        batch_op.drop_column("recruiter_name")
        batch_op.drop_column("notes")
        batch_op.drop_column("resume_version")
        batch_op.drop_column("application_date")
        batch_op.drop_column("application_status")
        batch_op.drop_column("resume_review_id")
        batch_op.drop_column("resume_optimization_id")
        batch_op.drop_column("ats_analysis_id")
        batch_op.drop_column("generated_resume_id")
