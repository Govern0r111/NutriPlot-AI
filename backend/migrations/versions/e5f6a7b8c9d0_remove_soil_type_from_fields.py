"""remove soil_type from fields

Revision ID: e5f6a7b8c9d0
Revises: d4e5f6a7b8c9
Create Date: 2026-04-20 12:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "e5f6a7b8c9d0"
down_revision = "d4e5f6a7b8c9"
branch_labels = None
depends_on = None


def upgrade():
    # Remove soil_type column from fields table
    op.drop_column("fields", "soil_type")


def downgrade():
    op.add_column(
        "fields", sa.Column("soil_type", sa.String(length=100), nullable=True)
    )
