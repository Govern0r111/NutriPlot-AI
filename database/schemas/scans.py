"""
Scans Table Schema Definition
Represents leaf scan analyses with spatial location data
"""

SCANS_TABLE_SQL = """
-- Scans Table
-- Stores leaf scan analysis results with spatial location
CREATE TABLE IF NOT EXISTS scans (
    -- Primary key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Relationships
    field_id UUID NOT NULL REFERENCES fields(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- Image storage references (Supabase Storage URLs)
    image_url TEXT NOT NULL,
    thumbnail_url TEXT,
    
    -- Spatial location (PostGIS point)
    -- SRID 4326 = WGS 84 (standard GPS coordinates)
    location GEOMETRY(POINT, 4326) NOT NULL,
    
    -- ML Model results
    deficiency_detected VARCHAR(50) NOT NULL,
    confidence_score NUMERIC(5, 4) NOT NULL CHECK (confidence_score BETWEEN 0 AND 1),
    severity VARCHAR(20),
    model_version VARCHAR(50) NOT NULL,
    
    -- Performance metrics
    processing_time_ms INTEGER CHECK (processing_time_ms > 0),
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    
    -- Soft delete support
    deleted_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraints
    CONSTRAINT valid_deficiency CHECK (
        deficiency_detected IN ('healthy', 'nitrogen', 'phosphorus', 'potassium', 'other')
    ),
    CONSTRAINT valid_severity CHECK (
        severity IS NULL OR severity IN ('low', 'medium', 'high')
    ),
    CONSTRAINT valid_location CHECK (ST_IsValid(location)),
    CONSTRAINT valid_image_url CHECK (LENGTH(TRIM(image_url)) > 0)
);

-- Comments for documentation
COMMENT ON TABLE scans IS 'Stores leaf scan analysis results with spatial location';
COMMENT ON COLUMN scans.id IS 'Unique identifier for the scan';
COMMENT ON COLUMN scans.field_id IS 'Reference to the field where scan was taken';
COMMENT ON COLUMN scans.user_id IS 'Reference to the user who created the scan';
COMMENT ON COLUMN scans.image_url IS 'Supabase Storage URL for the original scan image';
COMMENT ON COLUMN scans.thumbnail_url IS 'Supabase Storage URL for the thumbnail image';
COMMENT ON COLUMN scans.location IS 'PostGIS point geometry for scan location (SRID 4326)';
COMMENT ON COLUMN scans.deficiency_detected IS 'Type of nutrient deficiency detected';
COMMENT ON COLUMN scans.confidence_score IS 'ML model confidence (0.0 to 1.0)';
COMMENT ON COLUMN scans.severity IS 'Severity level of the deficiency';
COMMENT ON COLUMN scans.model_version IS 'Version of ML model used for analysis';
COMMENT ON COLUMN scans.processing_time_ms IS 'Processing time in milliseconds';
COMMENT ON COLUMN scans.created_at IS 'Timestamp when scan was created';
COMMENT ON COLUMN scans.deleted_at IS 'Timestamp when scan was soft deleted (NULL if active)';
"""

SCANS_INDEXES_SQL = """
-- Indexes for scans table

-- Index on field_id for efficient field scan queries
CREATE INDEX IF NOT EXISTS idx_scans_field_id ON scans(field_id) WHERE deleted_at IS NULL;

-- Index on user_id for efficient user scan queries
CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans(user_id) WHERE deleted_at IS NULL;

-- Spatial index on location for efficient spatial queries
CREATE INDEX IF NOT EXISTS idx_scans_location ON scans USING GIST(location) WHERE deleted_at IS NULL;

-- Index on created_at for sorting (most recent first)
CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at DESC) WHERE deleted_at IS NULL;

-- Index on deficiency_detected for filtering by deficiency type
CREATE INDEX IF NOT EXISTS idx_scans_deficiency ON scans(deficiency_detected) WHERE deleted_at IS NULL;

-- Index on deleted_at for soft delete queries
CREATE INDEX IF NOT EXISTS idx_scans_deleted_at ON scans(deleted_at);

-- Composite index for field scans by date
CREATE INDEX IF NOT EXISTS idx_scans_field_created ON scans(field_id, created_at DESC) WHERE deleted_at IS NULL;

-- Composite index for user scans by deficiency
CREATE INDEX IF NOT EXISTS idx_scans_user_deficiency ON scans(user_id, deficiency_detected) WHERE deleted_at IS NULL;

-- Index on confidence_score for quality filtering
CREATE INDEX IF NOT EXISTS idx_scans_confidence ON scans(confidence_score DESC) WHERE deleted_at IS NULL;
"""
