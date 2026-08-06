"""Create planner execution history tables.

Revision ID: 20260806_0009
Revises: 20260806_0008
Create Date: 2026-08-06 00:09:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260806_0009"
down_revision: str | None = "20260806_0008"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "planner_executions",
        sa.Column("workflow_id", sa.String(length=36), nullable=False),
        sa.Column("candidate_id", sa.String(length=36), nullable=False),
        sa.Column("job_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("generated_resume_id", sa.String(length=36), nullable=True),
        sa.Column("application_id", sa.String(length=36), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("workflow_id"),
    )
    op.create_index("ix_planner_executions_application_id", "planner_executions", ["application_id"], unique=False)
    op.create_index("ix_planner_executions_candidate_id", "planner_executions", ["candidate_id"], unique=False)
    op.create_index("ix_planner_executions_generated_resume_id", "planner_executions", ["generated_resume_id"], unique=False)
    op.create_index("ix_planner_executions_job_id", "planner_executions", ["job_id"], unique=False)

    op.create_table(
        "planner_step_executions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("workflow_id", sa.String(length=36), nullable=False),
        sa.Column("node_name", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
        sa.Column("retry_count", sa.Integer(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["workflow_id"], ["planner_executions.workflow_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("workflow_id", "node_name"),
    )
    op.create_index("ix_planner_step_executions_node_name", "planner_step_executions", ["node_name"], unique=False)
    op.create_index("ix_planner_step_executions_workflow_id", "planner_step_executions", ["workflow_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_planner_step_executions_workflow_id", table_name="planner_step_executions")
    op.drop_index("ix_planner_step_executions_node_name", table_name="planner_step_executions")
    op.drop_table("planner_step_executions")
    op.drop_index("ix_planner_executions_job_id", table_name="planner_executions")
    op.drop_index("ix_planner_executions_generated_resume_id", table_name="planner_executions")
    op.drop_index("ix_planner_executions_candidate_id", table_name="planner_executions")
    op.drop_index("ix_planner_executions_application_id", table_name="planner_executions")
    op.drop_table("planner_executions")
