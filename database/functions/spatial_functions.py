"""
Spatial Functions for Field and Scan Operations
PostGIS-based functions for geographic calculations
"""

# Calculate field area in square meters
CALCULATE_AREA_SQM = """
-- Function: Calculate area of a polygon in square meters
-- Uses geography type for accurate area calculation on Earth's surface
CREATE OR REPLACE FUNCTION calculate_area_sqm(poly GEOMETRY)
RETURNS NUMERIC AS $$
BEGIN
    RETURN ST_Area(poly::geography);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION calculate_area_sqm IS 'Calculate area of a polygon in square meters using geography';
"""

# Convert square meters to acres
CONVERT_SQM_TO_ACRES = """
-- Function: Convert square meters to acres
CREATE OR REPLACE FUNCTION sqm_to_acres(area_sqm NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    -- 1 acre = 4046.86 square meters
    RETURN area_sqm / 4046.86;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION sqm_to_acres IS 'Convert square meters to acres';
"""

# Convert square meters to hectares
CONVERT_SQM_TO_HECTARES = """
-- Function: Convert square meters to hectares
CREATE OR REPLACE FUNCTION sqm_to_hectares(area_sqm NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    -- 1 hectare = 10000 square meters
    RETURN area_sqm / 10000.0;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION sqm_to_hectares IS 'Convert square meters to hectares';
"""

# Calculate field area and return in both units
CALCULATE_FIELD_AREAS = """
-- Function: Calculate field area and return acres and hectares
CREATE OR REPLACE FUNCTION calculate_field_areas(poly GEOMETRY)
RETURNS TABLE(area_sqm NUMERIC, area_acres NUMERIC, area_hectares NUMERIC) AS $$
DECLARE
    sqm NUMERIC;
BEGIN
    sqm := ST_Area(poly::geography);
    RETURN QUERY SELECT 
        sqm,
        sqm / 4046.86 AS area_acres,
        sqm / 10000.0 AS area_hectares;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION calculate_field_areas IS 'Calculate field area in square meters, acres, and hectares';
"""

# Find field containing a point
FIND_FIELD_AT_LOCATION = """
-- Function: Find field that contains a given point
CREATE OR REPLACE FUNCTION find_field_at_location(
    point_location GEOMETRY,
    for_user_id UUID
)
RETURNS TABLE(
    field_id UUID,
    field_name VARCHAR,
    area_acres NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        f.id,
        f.name,
        f.area_acres
    FROM fields f
    WHERE 
        f.user_id = for_user_id
        AND f.deleted_at IS NULL
        AND ST_Contains(f.boundary, point_location)
    LIMIT 1;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION find_field_at_location IS 'Find field that contains a given point location';
"""

# Find scans within radius of a point
FIND_SCANS_WITHIN_RADIUS = """
-- Function: Find scans within a radius (in meters) of a point
CREATE OR REPLACE FUNCTION find_scans_within_radius(
    center_point GEOMETRY,
    radius_meters NUMERIC,
    for_user_id UUID
)
RETURNS TABLE(
    scan_id UUID,
    distance_meters NUMERIC,
    deficiency_detected VARCHAR,
    confidence_score NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.id,
        ST_Distance(s.location::geography, center_point::geography) AS distance,
        s.deficiency_detected,
        s.confidence_score
    FROM scans s
    WHERE 
        s.user_id = for_user_id
        AND s.deleted_at IS NULL
        AND ST_DWithin(s.location::geography, center_point::geography, radius_meters)
    ORDER BY distance ASC;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION find_scans_within_radius IS 'Find all scans within a radius (meters) of a point';
"""

# Validate polygon geometry
VALIDATE_POLYGON = """
-- Function: Validate polygon geometry
-- Checks for validity, self-intersections, and minimum area
CREATE OR REPLACE FUNCTION validate_polygon(poly GEOMETRY)
RETURNS TABLE(is_valid BOOLEAN, error_message TEXT) AS $$
DECLARE
    valid BOOLEAN;
    area_sqm NUMERIC;
BEGIN
    -- Check if geometry is valid
    IF NOT ST_IsValid(poly) THEN
        RETURN QUERY SELECT FALSE, ST_IsValidReason(poly);
        RETURN;
    END IF;
    
    -- Check if it's actually a polygon
    IF ST_GeometryType(poly) != 'ST_Polygon' THEN
        RETURN QUERY SELECT FALSE, 'Geometry must be a polygon';
        RETURN;
    END IF;
    
    -- Check minimum area (10 square meters)
    area_sqm := ST_Area(poly::geography);
    IF area_sqm < 10 THEN
        RETURN QUERY SELECT FALSE, 'Polygon area must be at least 10 square meters';
        RETURN;
    END IF;
    
    -- All checks passed
    RETURN QUERY SELECT TRUE, 'Polygon is valid'::TEXT;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION validate_polygon IS 'Validate polygon geometry for fields';
"""

# Get field centroid
GET_FIELD_CENTROID = """
-- Function: Get the centroid (center point) of a field
CREATE OR REPLACE FUNCTION get_field_centroid(field_boundary GEOMETRY)
RETURNS GEOMETRY AS $$
BEGIN
    RETURN ST_Centroid(field_boundary);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION get_field_centroid IS 'Get the centroid (center point) of a field boundary';
"""

# Check if point is within field
IS_POINT_IN_FIELD = """
-- Function: Check if a point is within a field boundary
CREATE OR REPLACE FUNCTION is_point_in_field(
    point_location GEOMETRY,
    field_boundary GEOMETRY
)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN ST_Contains(field_boundary, point_location);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION is_point_in_field IS 'Check if a point is within a field boundary';
"""

# Complete spatial functions setup
COMPLETE_SPATIAL_FUNCTIONS = """
-- Complete Spatial Functions Setup for NutriPlot AI
-- Run this to create all spatial utility functions

-- Calculate area in square meters
CREATE OR REPLACE FUNCTION calculate_area_sqm(poly GEOMETRY)
RETURNS NUMERIC AS $$
BEGIN
    RETURN ST_Area(poly::geography);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Convert square meters to acres
CREATE OR REPLACE FUNCTION sqm_to_acres(area_sqm NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    RETURN area_sqm / 4046.86;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Convert square meters to hectares
CREATE OR REPLACE FUNCTION sqm_to_hectares(area_sqm NUMERIC)
RETURNS NUMERIC AS $$
BEGIN
    RETURN area_sqm / 10000.0;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Calculate field areas (all units)
CREATE OR REPLACE FUNCTION calculate_field_areas(poly GEOMETRY)
RETURNS TABLE(area_sqm NUMERIC, area_acres NUMERIC, area_hectares NUMERIC) AS $$
DECLARE
    sqm NUMERIC;
BEGIN
    sqm := ST_Area(poly::geography);
    RETURN QUERY SELECT 
        sqm,
        sqm / 4046.86 AS area_acres,
        sqm / 10000.0 AS area_hectares;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Find field at location
CREATE OR REPLACE FUNCTION find_field_at_location(
    point_location GEOMETRY,
    for_user_id UUID
)
RETURNS TABLE(field_id UUID, field_name VARCHAR, area_acres NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT f.id, f.name, f.area_acres
    FROM fields f
    WHERE f.user_id = for_user_id
        AND f.deleted_at IS NULL
        AND ST_Contains(f.boundary, point_location)
    LIMIT 1;
END;
$$ LANGUAGE plpgsql STABLE;

-- Find scans within radius
CREATE OR REPLACE FUNCTION find_scans_within_radius(
    center_point GEOMETRY,
    radius_meters NUMERIC,
    for_user_id UUID
)
RETURNS TABLE(
    scan_id UUID,
    distance_meters NUMERIC,
    deficiency_detected VARCHAR,
    confidence_score NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.id,
        ST_Distance(s.location::geography, center_point::geography),
        s.deficiency_detected,
        s.confidence_score
    FROM scans s
    WHERE s.user_id = for_user_id
        AND s.deleted_at IS NULL
        AND ST_DWithin(s.location::geography, center_point::geography, radius_meters)
    ORDER BY ST_Distance(s.location::geography, center_point::geography) ASC;
END;
$$ LANGUAGE plpgsql STABLE;

-- Validate polygon
CREATE OR REPLACE FUNCTION validate_polygon(poly GEOMETRY)
RETURNS TABLE(is_valid BOOLEAN, error_message TEXT) AS $$
DECLARE
    area_sqm NUMERIC;
BEGIN
    IF NOT ST_IsValid(poly) THEN
        RETURN QUERY SELECT FALSE, ST_IsValidReason(poly);
        RETURN;
    END IF;
    IF ST_GeometryType(poly) != 'ST_Polygon' THEN
        RETURN QUERY SELECT FALSE, 'Geometry must be a polygon'::TEXT;
        RETURN;
    END IF;
    area_sqm := ST_Area(poly::geography);
    IF area_sqm < 10 THEN
        RETURN QUERY SELECT FALSE, 'Polygon area must be at least 10 square meters'::TEXT;
        RETURN;
    END IF;
    RETURN QUERY SELECT TRUE, 'Polygon is valid'::TEXT;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Get field centroid
CREATE OR REPLACE FUNCTION get_field_centroid(field_boundary GEOMETRY)
RETURNS GEOMETRY AS $$
BEGIN
    RETURN ST_Centroid(field_boundary);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Check if point is in field
CREATE OR REPLACE FUNCTION is_point_in_field(
    point_location GEOMETRY,
    field_boundary GEOMETRY
)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN ST_Contains(field_boundary, point_location);
END;
$$ LANGUAGE plpgsql IMMUTABLE;
"""
