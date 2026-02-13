"""
Fields Table Schema Definition
Represents agricultural fields with spatial boundaries
"""

FIELDS_TABLE_SQL = """
-- Fields Table
-- Stores agricultural field information with spatial boundaries
CREATE TABLE IF NOT EXISTS fields (
    -- Primary key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- User relationship (references Supabase auth.users)
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Field information
    name VARCHAR(255) NOT NULL,
    
    -- Spatial data (PostGIS geometry)
    -- SRID 4326 = WGS 84 (standard GPS coordinates)
    boundary GEOMETRY(POLYGON, 4326) NOT NULL,
    
    -- Calculated areas
    area_acres NUMERIC(10, 4) NOT NULL CHECK (area_acres > 0),
    area_hectares NUMERIC(10, 4) NOT NULL CHECK (area_hectares > 0),
    
    -- Optional field characteristics
    crop_type VARCHAR(100),
    soil_type VARCHAR(100),
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Soft delete support
    deleted_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    CONSTRAINT valid_field_name CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT valid_boundary CHECK (ST_IsValid(boundary))
);

-- Comments for documentation
COMMENT ON TABLE fields IS 'Stores agricultural field information with spatial boundaries';
COMMENT ON COLUMN fields.id IS 'Unique identifier for the field';
COMMENT ON COLUMN fields.user_id IS 'Reference to the user who owns this field (auth.users)';
COMMENT ON COLUMN fields.name IS 'Display name for the field';
COMMENT ON COLUMN fields.boundary IS 'PostGIS polygon geometry defining field boundaries (SRID 4326)';
COMMENT ON COLUMN fields.area_acres IS 'Field area calculated in acres';
COMMENT ON COLUMN fields.area_hectares IS 'Field area calculated in hectares';
COMMENT ON COLUMN fields.crop_type IS 'Type of crop grown in this field';
COMMENT ON COLUMN fields.soil_type IS 'Type of soil in this field';
COMMENT ON COLUMN fields.created_at IS 'Timestamp when field was created';
COMMENT ON COLUMN fields.updated_at IS 'Timestamp when field was last updated';
COMMENT ON COLUMN fields.deleted_at IS 'Timestamp when field was soft deleted (NULL if active)';
"""

FIELDS_INDEXES_SQL = """
-- Indexes for fields table

-- Index on user_id for efficient user field queries
CREATE INDEX IF NOT EXISTS idx_fields_user_id ON fields(user_id) WHERE deleted_at IS NULL;

-- Spatial index on boundary for efficient spatial queries
CREATE INDEX IF NOT EXISTS idx_fields_boundary ON fields USING GIST(boundary) WHERE deleted_at IS NULL;

-- Index on deleted_at for soft delete queries
CREATE INDEX IF NOT EXISTS idx_fields_deleted_at ON fields(deleted_at);

-- Index on created_at for sorting
CREATE INDEX IF NOT EXISTS idx_fields_created_at ON fields(created_at DESC) WHERE deleted_at IS NULL;

-- Composite index for user fields by creation date
CREATE INDEX IF NOT EXISTS idx_fields_user_created ON fields(user_id, created_at DESC) WHERE deleted_at IS NULL;
"""

FIELDS_TRIGGER_SQL = """
-- Trigger to automatically update updated_at timestamp

-- Create or replace the trigger function
CREATE OR REPLACE FUNCTION update_fields_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to fields table
DROP TRIGGER IF EXISTS trigger_fields_updated_at ON fields;
CREATE TRIGGER trigger_fields_updated_at
    BEFORE UPDATE ON fields
    FOR EACH ROW
    EXECUTE FUNCTION update_fields_updated_at();
"""
