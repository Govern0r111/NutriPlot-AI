"""
PostGIS Extension Setup
Enables spatial data types and functions in PostgreSQL
"""

POSTGIS_EXTENSION_SQL = """
-- Enable PostGIS extension for spatial data support
-- This must be run before creating any spatial tables

-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Verify PostGIS installation
-- SELECT PostGIS_Version();

-- Optional: Enable PostGIS topology support
-- CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Optional: Enable PostGIS raster support
-- CREATE EXTENSION IF NOT EXISTS postgis_raster;
"""

POSTGIS_VERIFICATION_SQL = """
-- Verification queries for PostGIS setup

-- Check PostGIS version
SELECT PostGIS_Version() AS postgis_version;

-- Check available spatial reference systems
SELECT COUNT(*) AS srid_count FROM spatial_ref_sys;

-- Verify SRID 4326 (WGS 84) exists
SELECT * FROM spatial_ref_sys WHERE srid = 4326;

-- List all PostGIS functions (sample)
SELECT proname, prosrc 
FROM pg_proc 
WHERE proname LIKE 'st_%' 
ORDER BY proname 
LIMIT 20;
"""
