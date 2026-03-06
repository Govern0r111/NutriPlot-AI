"""Make area_acres, area_hectares and crop_type nullable in fields table

Fields can be created without coordinates (no area) and without a crop type.
The initial migration set all three as NOT NULL which prevents saving a field
that has no boundary polygon.

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2026-03-01 00:00:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "d4e5f6a7b8c9"
down_revision: Union[str, None] = "c3d4e5f6a7b8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _is_nullable(table: str, column: str) -> bool:
    """Return True if the column already allows NULLs."""
    result = (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT is_nullable FROM information_schema.columns "
                "WHERE table_schema = 'public' AND table_name = :t AND column_name = :c"
            ),
            {"t": table, "c": column},
        )
        .fetchone()
    )
    if result is None:
        return True  # column doesn't exist – nothing to do
    return result[0].upper() == "YES"


def _column_exists(table: str, column: str) -> bool:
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
    conn = op.get_bind()

    # ── fields.area_acres  →  nullable ───────────────────────────────────────
    if _column_exists("fields", "area_acres") and not _is_nullable(
        "fields", "area_acres"
    ):
        conn.execute(
            sa.text("ALTER TABLE fields ALTER COLUMN area_acres DROP NOT NULL")
        )

    # ── fields.area_hectares  →  nullable ────────────────────────────────────
    if _column_exists("fields", "area_hectares") and not _is_nullable(
        "fields", "area_hectares"
    ):
        conn.execute(
            sa.text("ALTER TABLE fields ALTER COLUMN area_hectares DROP NOT NULL")
        )

    # ── fields.crop_type  →  nullable ────────────────────────────────────────
    if _column_exists("fields", "crop_type") and not _is_nullable(
        "fields", "crop_type"
    ):
        conn.execute(sa.text("ALTER TABLE fields ALTER COLUMN crop_type DROP NOT NULL"))


def downgrade() -> None:
    # Only restore constraints when there are no NULLs in these columns;
    # otherwise downgrade will fail intentionally.
    conn = op.get_bind()

    if _column_exists("fields", "crop_type") and _is_nullable("fields", "crop_type"):
        conn.execute(sa.text("ALTER TABLE fields ALTER COLUMN crop_type SET NOT NULL"))
    if _column_exists("fields", "area_hectares") and _is_nullable(
        "fields", "area_hectares"
    ):
        conn.execute(
            sa.text("ALTER TABLE fields ALTER COLUMN area_hectares SET NOT NULL")
        )
    if _column_exists("fields", "area_acres") and _is_nullable("fields", "area_acres"):
        conn.execute(sa.text("ALTER TABLE fields ALTER COLUMN area_acres SET NOT NULL"))
