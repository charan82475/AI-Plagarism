"""source match metadata"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20260312_0002"
down_revision = "20260312_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("sources")}

    with op.batch_alter_table("sources") as batch_op:
        if "match_type" not in columns:
            batch_op.add_column(sa.Column("match_type", sa.String(length=20), nullable=True))
        if "source_text" not in columns:
            batch_op.add_column(sa.Column("source_text", sa.Text(), nullable=True))

    op.execute("UPDATE sources SET match_type = 'exact' WHERE match_type IS NULL")
    op.execute("UPDATE sources SET source_text = '' WHERE source_text IS NULL")
    with op.batch_alter_table("sources") as batch_op:
        batch_op.alter_column("match_type", existing_type=sa.String(length=20), nullable=False)
        batch_op.alter_column("source_text", existing_type=sa.Text(), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("sources") as batch_op:
        batch_op.drop_column("source_text")
        batch_op.drop_column("match_type")
