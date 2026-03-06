"""Add description and soil_type columns to fields table

Revision ID: c3d4e5f6a7b8
Revises: b2d3e4f5a6b7
Create Date: 2026-03-01 00:00:00.000000

"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, None] = "b2d3e4f5a6b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _column_exists(table: str, column: str) -> bool:
    """Check whether a column already exists in a table."""
    result = (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_schema = 'public' AND table_name = :t AND column_name = :c"
            ),
            {"t": table, "c": column},
        )
        .fetchone()
    )
    return result is not None


def upgrade() -> None:
    # ── fields: description ──────────────────────────────────────────────────
    if not _column_exists("fields", "description"):
        op.add_column("fields", sa.Column("description", sa.Text(), nullable=True))

    # ── fields: soil_type ────────────────────────────────────────────────────
    # Guard: may already exist from an earlier manual migration
    if not _column_exists("fields", "soil_type"):
        op.add_column("fields", sa.Column("soil_type", sa.String(100), nullable=True))


def downgrade() -> None:
    conn = op.get_bind()
    for col in ["description", "soil_type"]:
        if _column_exists("fields", col):
            op.drop_column("fields", col)
