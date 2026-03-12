"""source metadata kind

Revision ID: 20260312_0007
Revises: 20260312_0006
Create Date: 2026-03-12 00:07:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20260312_0007"
down_revision = "20260312_0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("sources")}

    with op.batch_alter_table("sources") as batch_op:
        if "source_kind" not in columns:
            batch_op.add_column(sa.Column("source_kind", sa.String(length=20), nullable=True))
        if "source_title" not in columns:
            batch_op.add_column(sa.Column("source_title", sa.String(length=255), nullable=True))
        if "retrieval_method" not in columns:
            batch_op.add_column(sa.Column("retrieval_method", sa.String(length=40), nullable=True))

    op.execute("UPDATE sources SET source_kind = COALESCE(source_kind, 'reference')")
    op.execute("UPDATE sources SET source_title = COALESCE(source_title, '')")
    op.execute("UPDATE sources SET retrieval_method = COALESCE(retrieval_method, 'seed_corpus')")

    with op.batch_alter_table("sources") as batch_op:
        batch_op.alter_column("source_kind", existing_type=sa.String(length=20), nullable=False)
        batch_op.alter_column("retrieval_method", existing_type=sa.String(length=40), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("sources") as batch_op:
        batch_op.drop_column("retrieval_method")
        batch_op.drop_column("source_title")
        batch_op.drop_column("source_kind")
