# Database Quick Reference

Quick reference for common database operations in NutriPlot AI.

---

## 🔌 Connection

### Environment Variables
```bash
SUPABASE_DB_HOST=db.xxxxx.supabase.co
SUPABASE_DB_PASSWORD=your-password
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_SERVICE_KEY=your-service-key
```

### Python Connection
```python
from database.config import DatabaseConfig

# Get connection URL
db_url = DatabaseConfig.get_database_url()

# Async URL
async_url = DatabaseConfig.get_async_database_url()
```

### Direct psql
```bash
psql "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require"
```

---

## 🗃️ Schema Quick Reference

### Fields Table
```sql
id              UUID PRIMARY KEY
user_id         UUID REFERENCES auth.users
name            VARCHAR(255)
boundary        GEOMETRY(POLYGON, 4326)
area_acres      NUMERIC(10,4)
area_hectares   NUMERIC(10,4)
crop_type       VARCHAR(100)
soil_type       VARCHAR(100)
created_at      TIMESTAMPTZ
updated_at      TIMESTAMPTZ
deleted_at      TIMESTAMPTZ
```

### Scans Table
```sql
id                    UUID PRIMARY KEY
field_id              UUID REFERENCES fields
user_id               UUID REFERENCES auth.users
image_url             TEXT
thumbnail_url         TEXT
location              GEOMETRY(POINT, 4326)
deficiency_detected   VARCHAR(50)  -- healthy, nitrogen, phosphorus, potassium, other
confidence_score      NUMERIC(5,4) -- 0.0 to 1.0
severity              VARCHAR(20)  -- low, medium, high
model_version         VARCHAR(50)
processing_time_ms    INTEGER
created_at            TIMESTAMPTZ
deleted_at            TIMESTAMPTZ
```

---

## 📝 Common SQL Operations

### Create a Field
```sql
INSERT INTO fields (user_id, name, boundary, area_acres, area_hectares)
SELECT 
    'user-uuid'::UUID,
    'My Field',
    ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326),
    (SELECT sqm_to_acres(ST_Area(ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326)::geography))),
    (SELECT sqm_to_hectares(ST_Area(ST_GeomFromText('POLYGON((74.0 40.0, 74.01 40.0, 74.01 40.01, 74.0 40.01, 74.0 40.0))', 4326)::geography)))
RETURNING *;
```

### Create a Scan
```sql
INSERT INTO scans (
    field_id, user_id, image_url, location, 
    deficiency_detected, confidence_score, model_version
) VALUES (
    'field-uuid'::UUID,
    'user-uuid'::UUID,
    'storage/path/to/image.jpg',
    ST_GeomFromText('POINT(74.005 40.005)', 4326),
    'nitrogen',
    0.92,
    'v1.0.0'
) RETURNING *;
```

### Query User Fields
```sql
SELECT 
    id, name, area_acres, crop_type,
    ST_AsGeoJSON(boundary) as boundary_json
FROM fields
WHERE user_id = 'user-uuid'::UUID
    AND deleted_at IS NULL
ORDER BY created_at DESC;
```

### Query Field Scans
```sql
SELECT 
    id, deficiency_detected, confidence_score,
    ST_X(location) as longitude,
    ST_Y(location) as latitude,
    created_at
FROM scans
WHERE field_id = 'field-uuid'::UUID
    AND deleted_at IS NULL
ORDER BY created_at DESC
LIMIT 50;
```

### Find Nearby Scans
```sql
SELECT * FROM find_scans_within_radius(
    ST_GeomFromText('POINT(74.005 40.005)', 4326),
    1000,  -- 1000 meters
    'user-uuid'::UUID
);
```

### Get Field Health Summary
```sql
SELECT * FROM get_field_health_summary('field-uuid'::UUID);
```

---

## 🔧 Migrations

### Check Current Version
```bash
alembic current
```

### Apply Migrations
```bash
alembic upgrade head       # Latest version
alembic upgrade +1         # Next version
alembic upgrade 002        # Specific version
```

### Rollback
```bash
alembic downgrade -1       # Previous version
alembic downgrade base     # Initial state
```

### Create New Migration
```bash
alembic revision -m "description"                    # Empty
alembic revision --autogenerate -m "description"     # Auto-detect changes
```

---

## 🛠️ Utility Scripts

### Setup Database
```bash
cd database
python scripts/setup_database.py
```

### Health Check
```bash
python scripts/health_check.py
```

### Seed Test Data
```bash
python scripts/seed_data.py
```

---

## 🔍 Monitoring Queries

### Table Sizes
```sql
SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size('public.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size('public.'||tablename) DESC;
```

### Slow Queries
```sql
SELECT 
    query,
    calls,
    mean_exec_time,
    max_exec_time
FROM pg_stat_statements
WHERE mean_exec_time > 100
ORDER BY mean_exec_time DESC
LIMIT 20;
```

### Index Usage
```sql
SELECT 
    tablename,
    indexname,
    idx_scan,
    idx_tup_read
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan DESC;
```

### Connection Count
```sql
SELECT 
    count(*) as connections,
    state
FROM pg_stat_activity
WHERE datname = 'postgres'
GROUP BY state;
```

---

## 🗺️ Spatial Functions

### Calculate Area
```sql
SELECT calculate_area_sqm(boundary) FROM fields WHERE id = 'field-uuid';
```

### Convert Units
```sql
SELECT sqm_to_acres(10000);      -- Convert to acres
SELECT sqm_to_hectares(10000);   -- Convert to hectares
```

### Find Field at Point
```sql
SELECT * FROM find_field_at_location(
    ST_GeomFromText('POINT(74.005 40.005)', 4326),
    'user-uuid'::UUID
);
```

### Validate Polygon
```sql
SELECT * FROM validate_polygon(
    ST_GeomFromText('POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))', 4326)
);
```

---

## 📊 Analytics Functions

### Field Health
```sql
SELECT * FROM get_field_health_summary('field-uuid'::UUID);
```

### Deficiency Distribution
```sql
SELECT * FROM calculate_deficiency_percentages('field-uuid'::UUID);
```

### Scan Statistics
```sql
SELECT * FROM get_scan_statistics('field-uuid'::UUID);
```

### User Statistics
```sql
SELECT * FROM get_user_statistics('user-uuid'::UUID);
```

### Deficiency Trend
```sql
SELECT * FROM get_deficiency_trend('field-uuid'::UUID, 30);  -- Last 30 days
```

---

## 🔒 RLS Commands

### Check RLS Status
```sql
SELECT tablename, rowsecurity 
FROM pg_tables 
WHERE schemaname = 'public';
```

### View Policies
```sql
SELECT 
    schemaname, tablename, policyname, cmd
FROM pg_policies 
WHERE schemaname = 'public'
ORDER BY tablename, policyname;
```

### Test as User (in psql)
```sql
-- Set user context
SET LOCAL "request.jwt.claim.sub" = 'user-uuid';

-- Now queries will use RLS
SELECT * FROM fields;  -- Only sees own fields
```

---

## 📦 Backup & Restore

### Backup Database
```bash
pg_dump "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require" > backup.sql
```

### Backup Schema Only
```bash
pg_dump --schema-only "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require" > schema.sql
```

### Restore
```bash
psql "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require" < backup.sql
```

---

## 🐛 Troubleshooting

### Test Connection
```bash
python -c "from database.config import DatabaseConfig; import psycopg2; conn = psycopg2.connect(DatabaseConfig.get_database_url().replace('postgresql+psycopg2', 'postgresql')); print('Connected!')"
```

### Check PostGIS
```sql
SELECT PostGIS_Version();
```

### Reset Migration
```bash
alembic stamp base
alembic upgrade head
```

### Clear Cache
```bash
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

## 📞 Help

- Full Documentation: [database/README.md](README.md)
- Setup Guide: [database/SETUP_GUIDE.md](SETUP_GUIDE.md)
- Implementation Summary: [database/IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

---

**Keep this handy for quick database operations! 📋**
