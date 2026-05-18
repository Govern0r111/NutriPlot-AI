# NutriPlot AI - Database Infrastructure

**Database and Storage Engineer Documentation**

This directory contains all database-related code for the NutriPlot AI project, including schema definitions, migrations, functions, policies, and utility scripts.

---

## 📁 Directory Structure

```
database/
├── alembic.ini              # Alembic configuration
├── config.py                # Database configuration module
├── .env.example             # Environment variable template
├── README.md                # This file
├── migrations/              # Alembic migrations
│   ├── env.py              # Migration environment
│   ├── script.py.mako      # Migration template
│   └── versions/           # Migration versions
│       └── 001_create_initial_schema.py
├── schemas/                 # SQL schema definitions
│   ├── fields.py           # Fields table schema
│   ├── scans.py            # Scans table schema
│   └── postgis_setup.py    # PostGIS extension setup
├── functions/               # Database functions
│   ├── spatial_functions.py      # Spatial/geographic functions
│   └── aggregation_functions.py  # Analytics & statistics
├── policies/                # Row Level Security policies
│   ├── fields_rls.py       # RLS for fields table
│   ├── scans_rls.py        # RLS for scans table
│   └── storage_rls.py      # Storage bucket policies
└── scripts/                 # Utility scripts
    ├── setup_database.py   # Complete database setup
    ├── health_check.py     # Database health verification
    └── seed_data.py        # Sample data generator
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8+
- PostgreSQL client (psql)
- Supabase account and project
- Required Python packages:
  ```bash
  pip install alembic psycopg2-binary python-dotenv sqlalchemy geoalchemy2
  ```

### 2. Configuration

1. Copy the example environment file:
   ```bash
   cd database
   cp .env.example .env
   ```

2. Edit `.env` with your Supabase credentials:
   ```env
   SUPABASE_DB_HOST=your-project-ref.supabase.co
   SUPABASE_DB_PASSWORD=your-database-password
   SUPABASE_URL=https://your-project-ref.supabase.co
   SUPABASE_SERVICE_KEY=your-service-role-key
   ```

3. Get credentials from Supabase Dashboard:
   - Settings → Database → Connection String
   - Settings → API → Project URL and Service Key

### 3. Initial Setup

Run the complete database setup:

```bash
# From the database directory
python scripts/setup_database.py
```

This will:
- ✓ Enable PostGIS extension
- ✓ Create spatial functions
- ✓ Create aggregation functions
- ✓ Apply Row Level Security policies

### 4. Run Migrations

Apply database schema migrations:

```bash
# From the database directory
alembic upgrade head
```

### 5. Verify Installation

Run the health check script:

```bash
python scripts/health_check.py
```

---

## 📊 Database Schema

### Tables

#### **fields**
Stores agricultural field information with spatial boundaries.

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| user_id | UUID | Reference to auth.users |
| name | VARCHAR(255) | Field display name |
| boundary | GEOMETRY(POLYGON) | Field boundary (SRID 4326) |
| area_acres | NUMERIC(10,4) | Calculated area in acres |
| area_hectares | NUMERIC(10,4) | Calculated area in hectares |
| crop_type | VARCHAR(100) | Type of crop (optional) |
| soil_type | VARCHAR(100) | Type of soil (optional) |
| created_at | TIMESTAMPTZ | Creation timestamp |
| updated_at | TIMESTAMPTZ | Last update timestamp |
| deleted_at | TIMESTAMPTZ | Soft delete timestamp |

**Indexes:**
- `idx_fields_user_id` - Efficient user field queries
- `idx_fields_boundary` - GIST index for spatial queries
- `idx_fields_deleted_at` - Soft delete filtering

#### **scans**
Stores leaf scan analysis results with spatial location.

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| field_id | UUID | Reference to fields |
| user_id | UUID | Reference to auth.users |
| image_url | TEXT | Storage URL for image |
| thumbnail_url | TEXT | Storage URL for thumbnail |
| location | GEOMETRY(POINT) | Scan location (SRID 4326) |
| deficiency_detected | VARCHAR(50) | Deficiency type |
| confidence_score | NUMERIC(5,4) | Model confidence (0-1) |
| severity | VARCHAR(20) | Severity level |
| model_version | VARCHAR(50) | ML model version |
| processing_time_ms | INTEGER | Processing time |
| created_at | TIMESTAMPTZ | Creation timestamp |
| deleted_at | TIMESTAMPTZ | Soft delete timestamp |

**Constraints:**
- `deficiency_detected` must be one of: healthy, nitrogen, phosphorus, potassium, other
- `severity` must be one of: low, medium, high (or NULL for healthy)
- `confidence_score` must be between 0 and 1

**Indexes:**
- `idx_scans_field_id` - Field scan queries
- `idx_scans_location` - GIST index for spatial queries
- `idx_scans_deficiency` - Filter by deficiency type

---

## 🔒 Security

### Row Level Security (RLS)

Both `fields` and `scans` tables have RLS enabled. Users can only:
- View their own data
- Insert data for themselves
- Update their own data
- Delete their own data

Policies use `auth.uid()` to enforce user isolation.

### Storage Security

Two storage buckets with user-specific access:
- **leaf-scans** - Original scan images
- **leaf-thumbnails** - Thumbnail images

Folder structure: `{user_id}/{field_id}/{scan_id}.jpg`

---

## 🔧 Database Functions

### Spatial Functions

Located in `functions/spatial_functions.py`:

- `calculate_area_sqm(poly)` - Calculate polygon area in square meters
- `sqm_to_acres(area_sqm)` - Convert square meters to acres
- `sqm_to_hectares(area_sqm)` - Convert square meters to hectares
- `find_field_at_location(point, user_id)` - Find field containing a point
- `find_scans_within_radius(point, radius, user_id)` - Find nearby scans
- `validate_polygon(poly)` - Validate polygon geometry
- `get_field_centroid(boundary)` - Get center point of field
- `is_point_in_field(point, boundary)` - Check point containment

### Aggregation Functions

Located in `functions/aggregation_functions.py`:

- `get_field_health_summary(field_id)` - Comprehensive field health stats
- `calculate_deficiency_percentages(field_id)` - Deficiency distribution
- `get_scan_statistics(field_id)` - Detailed scan statistics
- `get_user_statistics(user_id)` - User-wide statistics
- `get_deficiency_trend(field_id, days)` - Deficiency trends over time
- `get_low_confidence_scans(user_id, threshold)` - Low confidence scans

---

## 🛠️ Utility Scripts

### setup_database.py
Complete database setup including functions and policies.

```bash
python scripts/setup_database.py
```

### health_check.py
Verify database health and configuration.

```bash
python scripts/health_check.py
```

Checks:
- Database connectivity
- PostGIS installation
- Required tables
- Spatial indexes
- RLS policies
- Custom functions

### seed_data.py
Generate sample data for testing.

```bash
python scripts/seed_data.py
```

Creates:
- 3 sample fields with different crops
- 10-15 scans per field with random deficiencies
- Realistic timestamps (last 30 days)

---

## 📝 Migrations

### Creating a New Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description"

# Create empty migration
alembic revision -m "description"
```

### Applying Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade to specific version
alembic upgrade <revision>

# Downgrade one version
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

---

## 🗺️ Working with Spatial Data

### Coordinate System

All spatial data uses **SRID 4326** (WGS 84):
- Standard GPS coordinates
- Longitude (X): -180 to 180
- Latitude (Y): -90 to 90

### Example Queries

**Create a field:**
```sql
INSERT INTO fields (user_id, name, boundary, area_acres, area_hectares)
SELECT 
    'user-uuid',
    'My Field',
    ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326),
    (SELECT sqm_to_acres(ST_Area(ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326)::geography))),
    (SELECT sqm_to_hectares(ST_Area(ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326)::geography)))
```

**Create a scan:**
```sql
INSERT INTO scans (field_id, user_id, image_url, location, deficiency_detected, confidence_score, model_version)
VALUES (
    'field-uuid',
    'user-uuid',
    'storage/path/to/image.jpg',
    ST_GeomFromText('POINT(74.005 40.005)', 4326),
    'nitrogen',
    0.92,
    'v1.0.0'
);
```

**Find scans near a location:**
```sql
SELECT * FROM find_scans_within_radius(
    ST_GeomFromText('POINT(74.005 40.005)', 4326),
    1000,  -- 1000 meters radius
    'user-uuid'
);
```

---

## 📈 Performance Optimization

### Indexes

All critical queries are indexed:
- User-specific queries (user_id indexes)
- Spatial queries (GIST indexes on geometry columns)
- Time-based queries (created_at indexes)
- Soft deletes (deleted_at indexes)

### Query Tips

1. **Always filter on user_id first** to leverage RLS and indexes
2. **Use geography casts for distance calculations**: `location::geography`
3. **Use spatial indexes with ST_DWithin** for radius queries
4. **Avoid `SELECT *`** - specify needed columns
5. **Use EXPLAIN ANALYZE** to verify index usage

### Connection Pooling

Configured in `config.py`:
- Pool size: 5 connections
- Max overflow: 10 connections
- Pool timeout: 30 seconds
- Pool recycle: 3600 seconds (1 hour)

---

## 🔍 Monitoring

### Query Performance

```sql
-- Enable query statistics
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- View slow queries
SELECT 
    query,
    calls,
    mean_exec_time,
    max_exec_time
FROM pg_stat_statements
WHERE mean_exec_time > 100  -- milliseconds
ORDER BY mean_exec_time DESC
LIMIT 20;
```

### Table Sizes

```sql
-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Index Usage

```sql
-- Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;
```

---

## 🚨 Troubleshooting

### Common Issues

**Connection refused:**
- Verify Supabase credentials in `.env`
- Check if IP is whitelisted in Supabase (if enabled)
- Ensure SSL mode is set to 'require'

**PostGIS not found:**
```sql
-- Enable PostGIS in Supabase SQL Editor
CREATE EXTENSION IF NOT EXISTS postgis;
```

**RLS blocking queries:**
- RLS policies require authenticated user context
- Use service role key for backend operations
- Use anon key for client-side operations with auth

**Migrations fail:**
```bash
# Check current version
alembic current

# Stamp database to specific version
alembic stamp head

# Retry migration
alembic upgrade head
```

---

## 📚 Additional Resources

### Documentation
- [PostGIS Documentation](https://postgis.net/documentation/)
- [Supabase Documentation](https://supabase.com/docs)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

### Coordinate System
- [EPSG:4326 - WGS 84](https://epsg.io/4326)
- [PostGIS Spatial Reference Systems](https://postgis.net/docs/using_postgis_dbmanagement.html#spatial_ref_sys)

---

## 🤝 For Backend Team

### Connection String
```python
from database.config import DatabaseConfig

# Get database URL for SQLAlchemy
db_url = DatabaseConfig.get_database_url()

# For async operations
async_db_url = DatabaseConfig.get_async_database_url()
```

### Running Migrations
```bash
cd database
alembic upgrade head
```

### Environment Variables
Set these in your backend `.env`:
```
SUPABASE_DB_HOST=...
SUPABASE_DB_PASSWORD=...
SUPABASE_URL=...
SUPABASE_SERVICE_KEY=...
```

---

## ✅ Checklist

The checklist below summarizes the database implementation phases.

**Phase 1: Setup**
- [x] Supabase project created
- [x] PostGIS enabled
- [x] Alembic configured

**Phase 2: Schema**
- [x] Fields table designed
- [x] Scans table designed
- [x] Indexes created

**Phase 3: Security**
- [x] RLS policies for fields
- [x] RLS policies for scans
- [x] Storage bucket policies defined

**Phase 4: Functions**
- [x] Spatial functions created
- [x] Aggregation functions created

**Phase 5: Testing**
- [x] Health check script
- [x] Sample data generator
- [x] Migration testing

---

## 📞 Support

For database-related questions or issues:
1. Check this README
2. Review the implementation summary: [database/IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
3. Run health check: `python scripts/health_check.py`
4. Contact Person 2 (Database Engineer)

---

**Last Updated:** 2026-02-12  
**Version:** 1.0.0  
**Maintained by:** Person 2 (Database and Storage Engineer)
