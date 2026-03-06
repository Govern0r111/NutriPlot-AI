"""Initial migration: users, fields, scans tables

Revision ID: 84c63ddd2e42
Revises: 
Create Date: 2026-02-12 19:09:05.156858

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from geoalchemy2 import Geometry


# revision identifiers, used by Alembic.
revision: str = "84c63ddd2e42"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial database tables"""

    # Enable PostGIS extension
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    # Create users table
    op.create_table(
        "users",
        sa.Column(
            "id", postgresql.UUID(as_uuid=False), primary_key=True, nullable=False
        ),
        sa.Column("email", sa.String(255), nullable=False, unique=True, index=True),
        sa.Column("full_name", sa.String(255), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("role", sa.String(50), nullable=False, server_default="farmer"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
            index=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True, index=True),
    )

    # Create fields table
    op.create_table(
        "fields",
        sa.Column(
            "id", postgresql.UUID(as_uuid=False), primary_key=True, nullable=False
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("crop_type", sa.String(100), nullable=False, index=True),
        sa.Column("area_hectares", sa.Float(), nullable=False),
        sa.Column(
            "boundary",
            Geometry("POLYGON", srid=4326, spatial_index=True),
            nullable=False,
        ),
        sa.Column(
            "center_point",
            Geometry("POINT", srid=4326, spatial_index=True),
            nullable=True,
        ),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("soil_type", sa.String(100), nullable=True),
        sa.Column("planting_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "is_active", sa.Boolean(), nullable=False, server_default="true", index=True
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
            index=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True, index=True),
    )

    # Create scans table
    op.create_table(
        "scans",
        sa.Column(
            "id", postgresql.UUID(as_uuid=False), primary_key=True, nullable=False
        ),
        sa.Column(
            "field_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("fields.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("image_url", sa.String(500), nullable=False),
        sa.Column("thumbnail_url", sa.String(500), nullable=True),
        sa.Column(
            "location", Geometry("POINT", srid=4326, spatial_index=True), nullable=True
        ),
        sa.Column(
            "status",
            sa.String(50),
            nullable=False,
            server_default="pending",
            index=True,
        ),
        sa.Column("ml_model_version", sa.String(50), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("detected_deficiency", sa.String(100), nullable=True, index=True),
        sa.Column("severity", sa.String(50), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("analysis_data", postgresql.JSONB(), nullable=True),
        sa.Column(
            "prescription_generated",
            sa.Boolean(),
            nullable=False,
            server_default="false",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
            index=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True, index=True),
    )

    # Create prescriptions table
    op.create_table(
        "prescriptions",
        sa.Column(
            "id", postgresql.UUID(as_uuid=False), primary_key=True, nullable=False
        ),
        sa.Column(
            "scan_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("scans.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
            index=True,
        ),
        sa.Column(
            "field_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("fields.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=False),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("deficiency_type", sa.String(100), nullable=False, index=True),
        sa.Column("severity", sa.String(50), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("fertilizer_type", sa.String(100), nullable=True),
        sa.Column("amount_kg_per_hectare", sa.Float(), nullable=True),
        sa.Column("application_method", sa.String(100), nullable=True),
        sa.Column("timing", sa.String(255), nullable=True),
        sa.Column("frequency", sa.String(100), nullable=True),
        sa.Column("duration_days", sa.Integer(), nullable=True),
        sa.Column("estimated_cost", sa.Float(), nullable=True),
        sa.Column("recommendations", sa.Text(), nullable=True),
        sa.Column(
            "status", sa.String(50), nullable=False, server_default="active", index=True
        ),
        sa.Column("applied_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("effectiveness_rating", sa.Integer(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
            index=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True, index=True),
    )

    # Create composite indexes
    op.create_index("idx_fields_user_crop", "fields", ["user_id", "crop_type"])
    op.create_index("idx_fields_user_active", "fields", ["user_id", "is_active"])
    op.create_index("idx_scans_field_status", "scans", ["field_id", "status"])
    op.create_index("idx_scans_user_created", "scans", ["user_id", "created_at"])


def downgrade() -> None:
    """Drop all tables in reverse order"""

    # Drop composite indexes
    op.drop_index("idx_scans_user_created", table_name="scans")
    op.drop_index("idx_scans_field_status", table_name="scans")
    op.drop_index("idx_fields_user_active", table_name="fields")
    op.drop_index("idx_fields_user_crop", table_name="fields")

    # Drop tables
    op.drop_table("prescriptions")
    op.drop_table("scans")
    op.drop_table("fields")
    op.drop_table("users")

    # Note: PostGIS extension is not dropped as it may be used by other databases
