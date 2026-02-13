"""create_initial_schema

Revision ID: 001
Revises: 
Create Date: 2026-02-12

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Create initial database schema with PostGIS support
    - Enable PostGIS extension
    - Create fields table
    - Create scans table
    - Create indexes
    - Create triggers
    """
    
    # Enable PostGIS extension
    op.execute('CREATE EXTENSION IF NOT EXISTS postgis;')
    
    # Create fields table
    op.execute("""
        CREATE TABLE IF NOT EXISTS fields (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            boundary GEOMETRY(POLYGON, 4326) NOT NULL,
            area_acres NUMERIC(10, 4) NOT NULL CHECK (area_acres > 0),
            area_hectares NUMERIC(10, 4) NOT NULL CHECK (area_hectares > 0),
            crop_type VARCHAR(100),
            soil_type VARCHAR(100),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
            deleted_at TIMESTAMP WITH TIME ZONE,
            CONSTRAINT valid_field_name CHECK (LENGTH(TRIM(name)) > 0),
            CONSTRAINT valid_boundary CHECK (ST_IsValid(boundary))
        );
    """)
    
    # Add comments to fields table
    op.execute("COMMENT ON TABLE fields IS 'Stores agricultural field information with spatial boundaries';")
    op.execute("COMMENT ON COLUMN fields.id IS 'Unique identifier for the field';")
    op.execute("COMMENT ON COLUMN fields.user_id IS 'Reference to the user who owns this field (auth.users)';")
    op.execute("COMMENT ON COLUMN fields.boundary IS 'PostGIS polygon geometry defining field boundaries (SRID 4326)';")
    
    # Create scans table
    op.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            field_id UUID NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
            user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
            image_url TEXT NOT NULL,
            thumbnail_url TEXT,
            location GEOMETRY(POINT, 4326) NOT NULL,
            deficiency_detected VARCHAR(50) NOT NULL,
            confidence_score NUMERIC(5, 4) NOT NULL CHECK (confidence_score BETWEEN 0 AND 1),
            severity VARCHAR(20),
            model_version VARCHAR(50) NOT NULL,
            processing_time_ms INTEGER CHECK (processing_time_ms > 0),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
            deleted_at TIMESTAMP WITH TIME ZONE,
            CONSTRAINT valid_deficiency CHECK (
                deficiency_detected IN ('healthy', 'nitrogen', 'phosphorus', 'potassium', 'other')
            ),
            CONSTRAINT valid_severity CHECK (
                severity IS NULL OR severity IN ('low', 'medium', 'high')
            ),
            CONSTRAINT valid_location CHECK (ST_IsValid(location)),
            CONSTRAINT valid_image_url CHECK (LENGTH(TRIM(image_url)) > 0)
        );
    """)
    
    # Add comments to scans table
    op.execute("COMMENT ON TABLE scans IS 'Stores leaf scan analysis results with spatial location';")
    op.execute("COMMENT ON COLUMN scans.id IS 'Unique identifier for the scan';")
    op.execute("COMMENT ON COLUMN scans.location IS 'PostGIS point geometry for scan location (SRID 4326)';")
    
    # Create indexes for fields table
    op.execute('CREATE INDEX IF NOT EXISTS idx_fields_user_id ON fields(user_id) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_fields_boundary ON fields USING GIST(boundary) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_fields_deleted_at ON fields(deleted_at);')
    op.execute('CREATE INDEX IF NOT EXISTS idx_fields_created_at ON fields(created_at DESC) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_fields_user_created ON fields(user_id, created_at DESC) WHERE deleted_at IS NULL;')
    
    # Create indexes for scans table
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_field_id ON scans(field_id) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans(user_id) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_location ON scans USING GIST(location) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at DESC) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_deficiency ON scans(deficiency_detected) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_deleted_at ON scans(deleted_at);')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_field_created ON scans(field_id, created_at DESC) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_user_deficiency ON scans(user_id, deficiency_detected) WHERE deleted_at IS NULL;')
    op.execute('CREATE INDEX IF NOT EXISTS idx_scans_confidence ON scans(confidence_score DESC) WHERE deleted_at IS NULL;')
    
    # Create trigger function for updated_at
    op.execute("""
        CREATE OR REPLACE FUNCTION update_fields_updated_at()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    
    # Apply trigger to fields table
    op.execute("""
        DROP TRIGGER IF EXISTS trigger_fields_updated_at ON fields;
        CREATE TRIGGER trigger_fields_updated_at
            BEFORE UPDATE ON fields
            FOR EACH ROW
            EXECUTE FUNCTION update_fields_updated_at();
    """)


def downgrade() -> None:
    """
    Remove all tables and extensions created in upgrade
    """
    # Drop triggers
    op.execute('DROP TRIGGER IF EXISTS trigger_fields_updated_at ON fields;')
    op.execute('DROP FUNCTION IF EXISTS update_fields_updated_at();')
    
    # Drop tables (in reverse order due to foreign keys)
    op.execute('DROP TABLE IF EXISTS scans CASCADE;')
    op.execute('DROP TABLE IF EXISTS fields CASCADE;')
    
    # Note: We don't drop PostGIS extension as it might be used by other schemas
    # op.execute('DROP EXTENSION IF EXISTS postgis CASCADE;')
