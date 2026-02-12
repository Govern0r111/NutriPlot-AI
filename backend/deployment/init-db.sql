-- ============================================================
-- NutriPlot AI - Database Initialization Script
-- ============================================================
--
-- This script runs on first database creation to set up
-- the PostgreSQL database with required extensions and settings
--
-- ============================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create database user (if not exists)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_user WHERE usename = 'nutriplot_user') THEN
        CREATE USER nutriplot_user WITH PASSWORD 'change_this_password';
    END IF;
END
$$;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE nutriplot_prod TO nutriplot_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO nutriplot_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO nutriplot_user;

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO nutriplot_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO nutriplot_user;

-- Configure PostGIS
ALTER DATABASE nutriplot_prod SET postgis.gdal_enabled_drivers TO 'ENABLE_ALL';
ALTER DATABASE nutriplot_prod SET postgis.enable_outdb_rasters TO True;

-- Create schema version tracking (for Alembic)
CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL,
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

GRANT ALL ON alembic_version TO nutriplot_user;

-- Performance optimizations
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;
ALTER SYSTEM SET work_mem = '16MB';
ALTER SYSTEM SET min_wal_size = '1GB';
ALTER SYSTEM SET max_wal_size = '4GB';

-- Connection settings
ALTER SYSTEM SET max_connections = 100;
ALTER SYSTEM SET listen_addresses = '*';

-- Note: Some settings require PostgreSQL restart to take effect
-- Run: SELECT pg_reload_conf(); to apply non-restart settings

-- Display PostGIS version
SELECT PostGIS_Version();
SELECT PostGIS_Full_Version();
