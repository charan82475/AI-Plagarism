"""subscription periods"""

from datetime import datetime

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "20260312_0006"
down_revision = "20260312_0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("subscriptions")}

    with op.batch_alter_table("subscriptions") as batch_op:
        if "current_period_start" not in columns:
            batch_op.add_column(
                sa.Column("current_period_start", sa.DateTime(), nullable=True),
            )
        if "current_period_end" not in columns:
            batch_op.add_column(
                sa.Column("current_period_end", sa.DateTime(), nullable=True),
            )

    now = datetime.utcnow().isoformat(sep=" ")
    op.execute(f"UPDATE subscriptions SET current_period_start = '{now}' WHERE current_period_start IS NULL")
    op.execute(f"UPDATE subscriptions SET current_period_end = '{now}' WHERE current_period_end IS NULL")
    with op.batch_alter_table("subscriptions") as batch_op:
        batch_op.alter_column(
            "current_period_start",
            existing_type=sa.DateTime(),
            nullable=False,
        )
        batch_op.alter_column(
            "current_period_end",
            existing_type=sa.DateTime(),
            nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table("subscriptions") as batch_op:
        batch_op.drop_column("current_period_end")
        batch_op.drop_column("current_period_start")
