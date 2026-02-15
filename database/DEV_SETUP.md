# Development Database Setup

## Overview

This document contains information for setting up and accessing the **development database** for NutriPlot AI.

---

## Database Access

### Connection Information

**Project**: NutriPlot AI - Development  
**Database Type**: PostgreSQL 14+ with PostGIS 3.3  
**Hosting**: Supabase  

### Environment Variables

Copy the `.env.example` file to `.env` and fill in these values:

```bash
# Database Connection
SUPABASE_DB_HOST=db.oluudlrdyevturvbrhvq.supabase.co
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=[REDACTED - See team credentials doc]

# Supabase API
SUPABASE_URL=https://oluudlrdyevturvbrhvq.supabase.co
SUPABASE_ANON_KEY=[REDACTED - See team credentials doc]
SUPABASE_SERVICE_KEY=[REDACTED - See team credentials doc]
```

**🔒 Security Note**: Never commit the actual `.env` file to Git. Credentials are shared separately via secure channels (1Password, LastPass, etc.)

---

## Development Database Structure

### Current Status

- **Tables**: 2 (fields, scans)
- **Indexes**: 14 (optimized for spatial and common queries)
- **Functions**: 14 (spatial calculations, aggregations)
- **RLS Policies**: 8 (user data isolation)
- **Storage Buckets**: 2 (leaf-scans, leaf-thumbnails)

### Test Data

The development database is populated with realistic test data:

- **Test User**: `test@nutriplot.ai`
- **Fields**: 3 sample fields (~234 acres each)
- **Scans**: 41 sample leaf scans with various deficiencies
- **Date Range**: Last 30 days

---

## Quick Start Guide

### 1. Clone Repository

```bash
git clone https://github.com/Govern0r111/NutriPlot-AI.git
cd NutriPlot-AI/database
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with actual credentials (get from team lead)
```

### 4. Verify Connection

```bash
python scripts/health_check.py
```

You should see:
```
✓ Database connection successful
✓ PostGIS is installed
✓ Tables exist (fields, scans)
✓ Indexes created
✓ RLS enabled
✓ Functions available
```

### 5. View Test Data

Connect with any PostgreSQL client using the connection string:

```
postgresql://postgres:[PASSWORD]@db.oluudlrdyevturvbrhvq.supabase.co:5432/postgres
```

**Recommended Clients**:
- pgAdmin 4
- DBeaver
- DataGrip
- Postico (Mac)

---

## Common Tasks

### Reset Development Database

⚠️ **Warning**: This will delete all data!

```bash
# Drop all data
python scripts/reset_dev_db.py

# Re-run migrations
cd ..
alembic upgrade head

# Re-seed test data
cd database
python scripts/seed_data.py
```

### Add More Test Data

```bash
python scripts/seed_data.py
# Enter different user UUID to create data for another user
```

### Run Health Check

```bash
python scripts/health_check.py
```

### Monitor Performance

```bash
python scripts/monitor_performance.py
```

### Check Storage Usage

```bash
python scripts/monitor_storage.py
```

---

## Database Schema

### Fields Table

Stores agricultural field boundaries and information.

```sql
fields (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id),
    name VARCHAR(255),
    boundary GEOMETRY(POLYGON, 4326),  -- GPS coordinates
    area_acres NUMERIC(10, 4),
    area_hectares NUMERIC(10, 4),
    crop_type VARCHAR(100),
    soil_type VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE  -- Soft delete
)
```

### Scans Table

Stores leaf scan analysis results with location data.

```sql
scans (
    id UUID PRIMARY KEY,
    field_id UUID REFERENCES fields(id),
    user_id UUID REFERENCES auth.users(id),
    image_url TEXT,                         -- Storage URL
    thumbnail_url TEXT,                     -- Storage URL
    location GEOMETRY(POINT, 4326),         -- GPS coordinates
    deficiency_detected VARCHAR(50),        -- healthy|nitrogen|phosphorus|potassium
    confidence_score NUMERIC(5, 4),         -- 0.0 to 1.0
    severity VARCHAR(20),                   -- low|medium|high
    model_version VARCHAR(50),
    processing_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE     -- Soft delete
)
```

---

## Security

### Row Level Security (RLS)

All tables have RLS enabled. Users can only:
- View their own data
- Insert their own data
- Update their own data
- Delete their own data

### Authentication

- Uses Supabase Auth (`auth.users` table)
- Backend must pass user JWT token with requests
- RLS policies enforce user isolation automatically

### Storage Security

- All buckets are **private** (require authentication)
- Users can only access files in their own folders
- Folder structure: `/{user_id}/{field_id}/{scan_id}.jpg`

---

## Troubleshooting

### Cannot Connect to Database

1. Check VPN/network connection
2. Verify `.env` file has correct credentials
3. Ensure SSL mode is set to 'require'
4. Check firewall settings

### Slow Queries

1. Run `EXPLAIN ANALYZE` on the query
2. Check if indexes are being used
3. Review query in `scripts/monitor_performance.py` output
4. Contact database team if query is >1000ms

### Missing Tables

Run migrations:
```bash
alembic upgrade head
```

### RLS Policy Errors

Ensure you're passing the correct user ID in queries. RLS automatically filters based on `auth.uid()`.

---

## Support

### Documentation

- **Setup Guide**: `database/SETUP_GUIDE.md`
- **Schema Details**: `database/README.md`
- **Storage Conventions**: `database/STORAGE_CONVENTIONS.md`
- **Backup/Recovery**: `database/BACKUP_RECOVERY.md`
- **Monitoring**: `database/MONITORING.md`

### Contact

- **Database Lead**: Person 2 (You!)
- **Backend Lead**: Person 1
- **GitHub**: https://github.com/Govern0r111/NutriPlot-AI
- **Issues**: Report bugs via GitHub Issues

---

## Notes for Team

1. **Never commit .env files** to Git
2. **Always use parameterized queries** to prevent SQL injection
3. **Test RLS policies** - they're enforced at database level
4. **Monitor query performance** - aim for <100ms on common queries
5. **Use spatial indexes** - always include `WHERE deleted_at IS NULL` in queries to use indexes
6. **Soft deletes** - set `deleted_at` timestamp instead of DELETE
7. **Migrations** - coordinate schema changes with database team

---

## Development vs Production

This is the **DEVELOPMENT** database. Key differences:

| Feature | Development | Production (Future) |
|---------|-------------|-------------------|
| Data | Test data, can be reset | Real user data |
| Backups | Daily (7 day retention) | Daily + PITR |
| Monitoring | Basic | Full alerting |
| Performance | Relaxed | Strict SLAs |
| Access | Team members | Service accounts only |

---

**Last Updated**: February 13, 2026  
**Version**: 1.0  
**Status**: Active - Ready for Development
