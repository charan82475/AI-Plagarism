"""classrooms and submissions"""

from alembic import op
import sqlalchemy as sa


revision = "20260312_0004"
down_revision = "20260312_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "classrooms",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("owner_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"]),
    )
    op.create_index("ix_classrooms_owner_id", "classrooms", ["owner_id"], unique=False)

    op.create_table(
        "assignments",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("classroom_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("instructions", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["classroom_id"], ["classrooms.id"]),
    )
    op.create_index("ix_assignments_classroom_id", "assignments", ["classroom_id"], unique=False)

    op.create_table(
        "submissions",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("assignment_id", sa.String(length=36), nullable=False),
        sa.Column("student_name", sa.String(length=120), nullable=False),
        sa.Column("student_identifier", sa.String(length=120), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["assignment_id"], ["assignments.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"]),
    )
    op.create_index("ix_submissions_assignment_id", "submissions", ["assignment_id"], unique=False)
    op.create_index("ix_submissions_document_id", "submissions", ["document_id"], unique=False)

    op.create_table(
        "submission_similarity_pairs",
        sa.Column("id", sa.String(length=36), primary_key=True, nullable=False),
        sa.Column("assignment_id", sa.String(length=36), nullable=False),
        sa.Column("submission_a_id", sa.String(length=36), nullable=False),
        sa.Column("submission_b_id", sa.String(length=36), nullable=False),
        sa.Column("similarity_score", sa.Float(), nullable=False),
        sa.Column("matched_sentence", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["assignment_id"], ["assignments.id"]),
        sa.ForeignKeyConstraint(["submission_a_id"], ["submissions.id"]),
        sa.ForeignKeyConstraint(["submission_b_id"], ["submissions.id"]),
    )
    op.create_index("ix_submission_pairs_assignment_id", "submission_similarity_pairs", ["assignment_id"], unique=False)
    op.create_index("ix_submission_pairs_submission_a_id", "submission_similarity_pairs", ["submission_a_id"], unique=False)
    op.create_index("ix_submission_pairs_submission_b_id", "submission_similarity_pairs", ["submission_b_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_submission_pairs_submission_b_id", table_name="submission_similarity_pairs")
    op.drop_index("ix_submission_pairs_submission_a_id", table_name="submission_similarity_pairs")
    op.drop_index("ix_submission_pairs_assignment_id", table_name="submission_similarity_pairs")
    op.drop_table("submission_similarity_pairs")
    op.drop_index("ix_submissions_document_id", table_name="submissions")
    op.drop_index("ix_submissions_assignment_id", table_name="submissions")
    op.drop_table("submissions")
    op.drop_index("ix_assignments_classroom_id", table_name="assignments")
    op.drop_table("assignments")
    op.drop_index("ix_classrooms_owner_id", table_name="classrooms")
    op.drop_table("classrooms")
