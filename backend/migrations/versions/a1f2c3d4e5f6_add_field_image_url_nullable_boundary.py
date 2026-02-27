"""add field_image_url and allow nullable boundary

Revision ID: a1f2c3d4e5f6
Revises: 84c63ddd2e42
Create Date: 2025-01-01 00:00:00.000000

Changes:
- Add field_image_url TEXT column to fields table (nullable)
- Allow NULL values in fields.boundary (was NOT NULL)
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1f2c3d4e5f6'
down_revision = '84c63ddd2e42'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add field_image_url column to fields
    op.add_column(
        'fields',
        sa.Column('field_image_url', sa.Text(), nullable=True)
    )

    # Allow NULL for boundary (fields can be created with image only, no polygon)
    op.alter_column(
        'fields',
        'boundary',
        existing_type=sa.Text(),  # Alembic treats PostGIS geometry as generic text/opaque
        nullable=True
    )


def downgrade() -> None:
    # Remove field_image_url column
    op.drop_column('fields', 'field_image_url')

    # Restore boundary NOT NULL constraint (will fail if any rows have NULL boundary)
    op.alter_column(
        'fields',
        'boundary',
        existing_type=sa.Text(),
        nullable=False
    )
