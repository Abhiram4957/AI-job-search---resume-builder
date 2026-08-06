"""Add deterministic resume extraction fields to candidate profiles.

Revision ID: 20260806_0002
Revises: 20260806_0001
Create Date: 2026-08-06 00:00:01
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0002"
down_revision: str | None = "20260806_0001"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("candidate_profiles", sa.Column("resume_file_path", sa.String(length=1024), nullable=True))
    op.add_column("candidate_profiles", sa.Column("raw_resume_text", sa.Text(), nullable=True))
    for column_name in (
        "education",
        "skills",
        "experience",
        "projects",
        "certifications",
        "achievements",
        "links",
    ):
        op.add_column(
            "candidate_profiles",
            sa.Column(column_name, sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
        )


def downgrade() -> None:
    for column_name in (
        "links",
        "achievements",
        "certifications",
        "projects",
        "experience",
        "skills",
        "education",
        "raw_resume_text",
        "resume_file_path",
    ):
        op.drop_column("candidate_profiles", column_name)
