"""Add is_optional flag on topics to distinguish Core vs Optional/Advanced tracks

Revision ID: 0002_topic_optional_flag
Revises: 0001_initial_schema
Create Date: 2026-12-22 21:00:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_topic_optional_flag"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("topics")}
    if "is_optional" not in columns:
        op.add_column(
            "topics",
            sa.Column("is_optional", sa.Boolean(), nullable=False, server_default=sa.false()),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {col["name"] for col in inspector.get_columns("topics")}
    if "is_optional" in columns:
        op.drop_column("topics", "is_optional")
