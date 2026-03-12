"""assignment analysis jobs"""

from alembic import op
import sqlalchemy as sa


revision = "20260312_0005"
down_revision = "20260312_0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "assignment_analysis_jobs",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("assignment_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["assignment_id"], ["assignments.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index(
        "ix_assignment_analysis_jobs_assignment_id",
        "assignment_analysis_jobs",
        ["assignment_id"],
        unique=False,
    )
    op.create_index(
        "ix_assignment_analysis_jobs_user_id",
        "assignment_analysis_jobs",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_assignment_analysis_jobs_user_id", table_name="assignment_analysis_jobs")
    op.drop_index("ix_assignment_analysis_jobs_assignment_id", table_name="assignment_analysis_jobs")
    op.drop_table("assignment_analysis_jobs")
