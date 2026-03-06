"""Add missing columns to scans and fields tables

Revision ID: b2d3e4f5a6b7
Revises: a1f2c3d4e5f6
Create Date: 2026-02-27 00:00:00.000000

"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision: str = "b2d3e4f5a6b7"
down_revision: Union[str, None] = "a1f2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _column_exists(table: str, column: str) -> bool:
    """Check if a column already exists in a table."""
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


def _is_column_nullable(table: str, column: str) -> bool:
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
        return True  # column doesn't exist → nothing to do
    return result[0].upper() == "YES"


def upgrade() -> None:
    conn = op.get_bind()

    # ── scans: updated_at ────────────────────────────────────────────────────
    if not _column_exists("scans", "updated_at"):
        op.add_column(
            "scans",
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=True,
                server_default=sa.text("now()"),
            ),
        )
        conn.execute(
            sa.text("UPDATE scans SET updated_at = created_at WHERE updated_at IS NULL")
        )

    # ── scans: deleted_at ────────────────────────────────────────────────────
    if not _column_exists("scans", "deleted_at"):
        op.add_column(
            "scans", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True)
        )

    # ── scans: deficiency_detected ───────────────────────────────────────────
    if not _column_exists("scans", "deficiency_detected"):
        op.add_column(
            "scans", sa.Column("deficiency_detected", sa.String(100), nullable=True)
        )
        if _column_exists("scans", "detected_deficiency"):
            conn.execute(
                sa.text(
                    "UPDATE scans SET deficiency_detected = detected_deficiency "
                    "WHERE deficiency_detected IS NULL AND detected_deficiency IS NOT NULL"
                )
            )

    # ── scans: model_version ─────────────────────────────────────────────────
    if not _column_exists("scans", "model_version"):
        op.add_column("scans", sa.Column("model_version", sa.String(50), nullable=True))
        if _column_exists("scans", "ml_model_version"):
            conn.execute(
                sa.text(
                    "UPDATE scans SET model_version = ml_model_version "
                    "WHERE model_version IS NULL AND ml_model_version IS NOT NULL"
                )
            )

    # ── scans: processing_time_ms ────────────────────────────────────────────
    if not _column_exists("scans", "processing_time_ms"):
        op.add_column(
            "scans", sa.Column("processing_time_ms", sa.Integer(), nullable=True)
        )

    # ── scans: field_id nullable (only if currently NOT NULL) ────────────────
    if _column_exists("scans", "field_id") and not _is_column_nullable(
        "scans", "field_id"
    ):
        conn.execute(sa.text("ALTER TABLE scans ALTER COLUMN field_id DROP NOT NULL"))

    # ── fields: area_acres ───────────────────────────────────────────────────
    if not _column_exists("fields", "area_acres"):
        op.add_column("fields", sa.Column("area_acres", sa.Float(), nullable=True))
        if _column_exists("fields", "area_hectares"):
            conn.execute(
                sa.text(
                    "UPDATE fields SET area_acres = area_hectares * 2.47105 "
                    "WHERE area_hectares IS NOT NULL AND area_acres IS NULL"
                )
            )

    # ── fields: notes ────────────────────────────────────────────────────────
    if not _column_exists("fields", "notes"):
        op.add_column("fields", sa.Column("notes", sa.Text(), nullable=True))

    # ── indexes (use IF NOT EXISTS to avoid aborting the transaction) ─────────
    conn.execute(
        sa.text("CREATE INDEX IF NOT EXISTS idx_scans_deleted_at ON scans (deleted_at)")
    )
    conn.execute(
        sa.text(
            "CREATE INDEX IF NOT EXISTS idx_scans_deficiency ON scans (deficiency_detected)"
        )
    )
    conn.execute(
        sa.text(
            "CREATE INDEX IF NOT EXISTS idx_fields_deleted_at ON fields (deleted_at)"
            if _column_exists("fields", "deleted_at")
            else "SELECT 1"
        )
    )


def downgrade() -> None:
    conn = op.get_bind()

    conn.execute(sa.text("DROP INDEX IF EXISTS idx_fields_deleted_at"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_scans_deficiency"))
    conn.execute(sa.text("DROP INDEX IF EXISTS idx_scans_deleted_at"))

    for col in ["notes", "area_acres"]:
        if _column_exists("fields", col):
            op.drop_column("fields", col)

    for col in [
        "processing_time_ms",
        "model_version",
        "deficiency_detected",
        "deleted_at",
        "updated_at",
    ]:
        if _column_exists("scans", col):
            op.drop_column("scans", col)
