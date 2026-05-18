# NutriPlot AI - Database Setup Guide

Complete step-by-step guide for setting up the NutriPlot AI database infrastructure.

---

## Prerequisites

### 1. Supabase Account Setup

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Create a new project:
   - Choose project name: `nutriplot-ai`
   - Set database password (save this securely!)
   - Select region closest to your users
   - Wait for project initialization (~2 minutes)

### 2. Get Supabase Credentials

From your Supabase Dashboard:

**Database Connection:**
- Go to Settings → Database
- Find "Connection string" section
- Copy the values:
  - Host: `db.xxxxx.supabase.co`
  - Port: `5432`
  - Database: `postgres`
  - User: `postgres`
  - Password: [your database password]

**API Credentials:**
- Go to Settings → API
- Copy:
  - Project URL: `https://xxxxx.supabase.co`
  - anon/public key: `eyJh...`
  - service_role key: `eyJh...` (keep this secret!)

### 3. Install Python Packages

```bash
cd database
pip install -r requirements.txt
```

Required packages:
- alembic (database migrations)
- psycopg2-binary (PostgreSQL driver)
- SQLAlchemy (ORM)
- GeoAlchemy2 (spatial ORM)
- python-dotenv (environment variables)

---

## Setup Steps

### Step 1: Configure Environment Variables

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your actual credentials:
   ```env
   SUPABASE_DB_HOST=db.xxxxx.supabase.co
   SUPABASE_DB_PORT=5432
   SUPABASE_DB_NAME=postgres
   SUPABASE_DB_USER=postgres
   SUPABASE_DB_PASSWORD=your-actual-password-here
   
   SUPABASE_URL=https://xxxxx.supabase.co
   SUPABASE_ANON_KEY=your-anon-key-here
   SUPABASE_SERVICE_KEY=your-service-key-here
   
   DATABASE_POOL_SIZE=5
   DATABASE_MAX_OVERFLOW=10
   DATABASE_POOL_TIMEOUT=30
   DATABASE_POOL_RECYCLE=3600
   
   DATABASE_ECHO=false
   DATABASE_QUERY_TIMEOUT=30000
   ```

3. **Important:** Add `.env` to `.gitignore`:
   ```bash
   echo ".env" >> .gitignore
   ```

### Step 2: Enable PostGIS Extension

PostGIS is required for spatial data support.

**Option A: Supabase Dashboard (Recommended)**
1. Go to your Supabase project
2. Open SQL Editor
3. Run this query:
   ```sql
   CREATE EXTENSION IF NOT EXISTS postgis;
   ```
4. Verify installation:
   ```sql
   SELECT PostGIS_Version();
   ```

**Option B: Using psql**
```bash
psql "postgresql://postgres:your-password@db.xxxxx.supabase.co:5432/postgres?sslmode=require"
CREATE EXTENSION IF NOT EXISTS postgis;
```

### Step 3: Run Initial Migrations

Create the database schema (tables, indexes, triggers):

```bash
# From the database directory
alembic upgrade head
```

This will:
- Create `fields` table
- Create `scans` table
- Create all indexes
- Set up triggers for `updated_at`
- Apply Row Level Security policies

Verify success:
```bash
alembic current
# Should show: 002 (head)
```

### Step 4: Create Database Functions

Run the setup script to create all custom functions:

```bash
python scripts/setup_database.py
```

This creates:
- Spatial calculation functions
- Area conversion functions
- Aggregation and statistics functions
- Field and scan query functions

### Step 5: Set Up Storage Buckets

**Create Buckets in Supabase Dashboard:**

1. Go to Storage → Buckets
2. Create bucket: `leaf-scans`
   - Name: `leaf-scans`
   - Public bucket: ❌ (keep private)
   - File size limit: 10 MB
   - Allowed MIME types: `image/jpeg, image/png`
   
3. Create bucket: `leaf-thumbnails`
   - Name: `leaf-thumbnails`
   - Public bucket: ❌ (keep private)
   - File size limit: 2 MB
   - Allowed MIME types: `image/jpeg, image/png`

**Apply Storage Policies:**

Go to Storage → Policies and run these SQL statements in SQL Editor:

```sql
-- Policies for leaf-scans bucket
CREATE POLICY "Users can upload own leaf scans"
ON storage.objects FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can view own leaf scans"
ON storage.objects FOR SELECT
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can update own leaf scans"
ON storage.objects FOR UPDATE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can delete own leaf scans"
ON storage.objects FOR DELETE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Policies for leaf-thumbnails bucket (same pattern)
CREATE POLICY "Users can upload own thumbnails"
ON storage.objects FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can view own thumbnails"
ON storage.objects FOR SELECT
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can update own thumbnails"
ON storage.objects FOR UPDATE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

CREATE POLICY "Users can delete own thumbnails"
ON storage.objects FOR DELETE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
```

### Step 6: Verify Installation

Run the health check script:

```bash
python scripts/health_check.py
```

Expected output:
```
✓ Database connection successful
✓ PostGIS is installed
✓ Table 'fields' exists
✓ Table 'scans' exists
✓ Index 'idx_fields_boundary' exists
✓ Index 'idx_scans_location' exists
✓ RLS enabled on 'fields'
✓ RLS enabled on 'scans'
✓ Function 'calculate_area_sqm' exists
✓ All checks passed!
```

### Step 7: Seed Sample Data (Optional)

For development and testing:

```bash
python scripts/seed_data.py
```

**Note:** You need a valid user UUID from Supabase Auth. Options:
1. Create a test user in Supabase Dashboard (Authentication → Users)
2. Use the script's generated UUID (for testing without auth)

---

## Verification Checklist

After setup, verify everything works:

### Database Connection
```bash
psql "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require"
```

### Check Tables
```sql
\dt
-- Should show: fields, scans
```

### Check PostGIS
```sql
SELECT PostGIS_Version();
-- Should return version info
```

### Check RLS Policies
```sql
SELECT tablename, policyname 
FROM pg_policies 
WHERE schemaname = 'public'
ORDER BY tablename, policyname;
-- Should show 4 policies for each table
```

### Check Functions
```sql
\df
-- Should list all custom functions
```

### Test Spatial Query
```sql
SELECT calculate_area_sqm(
    ST_GeomFromText('POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))', 4326)
);
-- Should return a numeric value
```

---

## Next Steps

### For Backend Team

Share these with Person 1 (Backend Engineer):

1. **Connection Details:**
   - Database URL format from `config.py`
   - Environment variables needed

2. **Schema Documentation:**
   - Tables: fields, scans
   - Relationships and constraints
   - Available functions

3. **Sample Queries:**
   - How to create fields
   - How to create scans
   - How to query spatial data

### For Frontend Team

Share these with Person 3 (Frontend Engineer):

1. **Supabase Client Setup:**
   - Project URL
   - Anon key (safe for client-side)
   - Storage bucket names

2. **Data Structures:**
   - Field object structure
   - Scan object structure
   - Deficiency types

---

## Troubleshooting

### Connection Issues

**Error: "could not connect to server"**
- Verify host, port, password in `.env`
- Check Supabase project is running
- Ensure SSL mode is 'require'

**Error: "SSL connection has been closed unexpectedly"**
- Update psycopg2: `pip install --upgrade psycopg2-binary`
- Try different SSL mode in connection string

### PostGIS Issues

**Error: "type 'geometry' does not exist"**
- PostGIS extension not enabled
- Run: `CREATE EXTENSION IF NOT EXISTS postgis;`

**Error: "function ST_GeomFromText does not exist"**
- PostGIS functions not loaded
- Re-run PostGIS extension creation

### Migration Issues

**Error: "relation already exists"**
```bash
# Check current state
alembic current

# If tables exist but no migration recorded:
alembic stamp head

# Then retry
alembic upgrade head
```

**Error: "can't locate revision identified by"**
```bash
# Reset migration history
alembic stamp base
alembic upgrade head
```

### RLS Issues

**Error: "new row violates row-level security policy"**
- RLS policies require authenticated user context
- Backend must use service_role key for admin operations
- Frontend must authenticate users first

---

## Maintenance

### Regular Tasks

**Weekly:**
- Review slow query log
- Check database size: `SELECT pg_size_pretty(pg_database_size('postgres'));`
- Monitor connection count

**Monthly:**
- Run VACUUM ANALYZE
- Review and optimize indexes
- Update dependencies: `pip install --upgrade -r requirements.txt`

**As Needed:**
- Create new migrations for schema changes
- Update functions for new features
- Review and update RLS policies

### Backup Procedures

**Manual Backup:**
```bash
pg_dump "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require" > backup.sql
```

**Restore from Backup:**
```bash
psql "postgresql://postgres:PASSWORD@HOST:5432/postgres?sslmode=require" < backup.sql
```

**Supabase Automatic Backups:**
- Enabled by default
- 7-day retention
- Point-in-time recovery available
- Access via Dashboard → Database → Backups

---

## Resources

- [Database README](README.md) - Comprehensive documentation
- [Implementation Summary](IMPLEMENTATION_SUMMARY.md) - Complete task checklist
- [PostGIS Documentation](https://postgis.net/documentation/)
- [Supabase Documentation](https://supabase.com/docs)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)

---

**Setup Complete! 🎉**

You now have a fully configured database infrastructure for NutriPlot AI with:
- ✓ PostgreSQL with PostGIS
- ✓ Complete schema (fields, scans)
- ✓ Row Level Security
- ✓ Spatial functions
- ✓ Storage buckets
- ✓ Migration framework

Contact Person 2 (Database Engineer) for any questions or issues.
