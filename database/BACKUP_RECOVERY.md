# Backup and Recovery Guide - NutriPlot AI Database

This guide covers all backup and recovery procedures for the NutriPlot AI database infrastructure.

---

## Table of Contents
1. [Automatic Backups (Supabase)](#automatic-backups-supabase)
2. [Manual Backup Procedures](#manual-backup-procedures)
3. [Recovery Procedures](#recovery-procedures)
4. [Backup Schedule](#backup-schedule)
5. [Recovery Time Objectives](#recovery-time-objectives)

---

## Automatic Backups (Supabase)

### Enable Automatic Daily Backups

#### Step 1: Navigate to Database Settings
1. Go to your Supabase Dashboard
2. Select your project
3. Click **Database** in the left sidebar
4. Click **Backups** tab

#### Step 2: Configure Backup Settings

**For Free Tier:**
- Daily backups: Enabled by default
- Retention: 7 days
- Point-in-Time Recovery (PITR): Not available

**For Pro Tier and Above:**
- Daily backups: Enabled by default
- Retention: Configurable (7-30 days)
- Point-in-Time Recovery (PITR): Available
- Backup frequency: Every 6 hours

#### Step 3: Enable Point-in-Time Recovery (PITR)

**Requirements:**
- Pro plan or higher
- $0.125 per GB stored

**To Enable:**
1. Go to **Database** → **Backups**
2. Toggle **Enable Point-in-Time Recovery**
3. Configure retention period (typically 7 days)
4. Click **Enable**

**What PITR Provides:**
- Restore to any point in time within retention window
- Recovery Point Objective (RPO): Down to the second
- Useful for recovering from accidental deletions or corruptions

### Backup Schedule

#### Supabase Automated Backups
```
Daily Backups:
- Frequency: Once per day at 00:00 UTC
- Retention: 7 days (Free), 7-30 days (Pro+)
- Type: Full database dump
- Includes: Schema + Data + Extensions

PITR Backups (Pro+):
- Frequency: Continuous WAL archiving
- Retention: Configurable (7-30 days)
- Type: Write-Ahead Log (WAL) files
- Granularity: Point-in-time (to the second)
```

### Verify Backups

#### Check Backup Status
1. Go to **Database** → **Backups**
2. View list of available backups
3. Check last backup date/time
4. Verify backup size is reasonable

#### Expected Backup Sizes
```
Initial (Empty Schema): ~1-5 MB
With 100 fields + 1,000 scans: ~10-20 MB
With 1,000 fields + 10,000 scans: ~100-200 MB
```

---

## Manual Backup Procedures

### Prerequisites

**Install PostgreSQL Client Tools:**
```powershell
# Windows (using Chocolatey)
choco install postgresql

# Or download from: https://www.postgresql.org/download/windows/
```

**Get Connection Details:**
```
Host: db.oluudlrdyevturvbrhvq.supabase.co
Port: 5432
Database: postgres
User: postgres
Password: [from .env file]
```

### Backup Scripts

#### 1. Schema-Only Backup

**Purpose:** Backup only the database structure (tables, indexes, functions, policies)

**Script:** `scripts/backup_schema.py`

```bash
python scripts/backup_schema.py
```

**Output:** `backups/schema_YYYYMMDD_HHMMSS.sql`

**Use Case:**
- Before making schema changes
- Sharing schema with team
- Recreating database structure

#### 2. Full Backup (Schema + Data)

**Purpose:** Complete backup including all data

**Script:** `scripts/backup_full.py`

```bash
python scripts/backup_full.py
```

**Output:** `backups/full_YYYYMMDD_HHMMSS.sql`

**Use Case:**
- Regular scheduled backups
- Before major updates
- Disaster recovery preparation

#### 3. Data-Only Backup

**Purpose:** Backup only the data (for testing/seeding)

**Script:** `scripts/backup_data.py`

```bash
python scripts/backup_data.py
```

**Output:** `backups/data_YYYYMMDD_HHMMSS.sql`

**Use Case:**
- Creating test datasets
- Data migration
- Sharing sample data

### Backup Script Usage

#### Basic Usage
```bash
# Schema only
python scripts/backup_schema.py

# Full backup
python scripts/backup_full.py

# Data only
python scripts/backup_data.py
```

#### Advanced Options
```bash
# Custom output location
python scripts/backup_full.py --output-dir D:/backups

# Compress backup (gzip)
python scripts/backup_full.py --compress

# Include specific tables only
python scripts/backup_data.py --tables fields scans
```

### Storage Bucket Backups

**Note:** Supabase storage buckets (leaf-scans, leaf-thumbnails) are NOT included in database backups.

**To Backup Storage:**
1. Use Supabase CLI to download all files
2. Or use the storage API to enumerate and download files
3. Store in cloud storage (S3, Google Cloud Storage, etc.)

**Backup Script Placeholder:**
```bash
# TODO: Implement storage bucket backup
# This requires Supabase Python client
python scripts/backup_storage.py
```

---

## Recovery Procedures

### Scenario 1: Restore from Supabase Dashboard Backup

**Use Case:** Database corruption, accidental deletion (whole database)

**Steps:**
1. Go to **Database** → **Backups**
2. Find the backup to restore
3. Click **Restore** next to the backup
4. Select restoration method:
   - **Replace current database** (destructive)
   - **Create new project** (safe, recommended)
5. Confirm and wait for restoration (5-15 minutes)
6. Update connection strings in applications

**Recovery Time Objective (RTO):** 15-30 minutes

**Recovery Point Objective (RPO):** Up to 24 hours (daily backups)

### Scenario 2: Point-in-Time Recovery (PITR)

**Use Case:** Restore to specific moment before incident

**Requirements:** Pro plan with PITR enabled

**Steps:**
1. Go to **Database** → **Backups**
2. Click **Point in Time Recovery**
3. Select date and time to restore to
4. Choose restoration method:
   - **Replace current database** (destructive)
   - **Create new project** (recommended)
5. Confirm and wait (10-20 minutes)
6. Verify data integrity
7. Update connection strings

**RTO:** 20-40 minutes

**RPO:** Seconds (can restore to exact moment)

### Scenario 3: Restore from Manual Backup

**Use Case:** Restore to specific manual backup, migration to new instance

**Steps:**

#### 3.1 Restore to Fresh Database
```bash
# Create new Supabase project (or use existing empty one)
# Get connection details

# Restore schema + data
psql "postgresql://postgres:[password]@[host]:5432/postgres" < backups/full_20260212_143000.sql
```

#### 3.2 Restore Schema Only
```bash
psql "postgresql://postgres:[password]@[host]:5432/postgres" < backups/schema_20260212_143000.sql
```

#### 3.3 Using Python Script
```bash
python scripts/restore_backup.py --file backups/full_20260212_143000.sql
```

**RTO:** 30-60 minutes

**RPO:** Depends on backup age

### Scenario 4: Selective Table Recovery

**Use Case:** Restore specific table(s) from backup

**Steps:**

#### Extract Specific Table from Backup
```bash
# Extract fields table only
pg_restore -t fields backups/full_20260212_143000.sql > fields_only.sql

# Restore to database
psql "postgresql://postgres:[password]@[host]:5432/postgres" < fields_only.sql
```

#### Or Use Custom Script
```bash
python scripts/restore_table.py --table fields --from-backup backups/full_20260212_143000.sql
```

### Data Integrity Verification

**After Any Restore, Run These Checks:**

#### 1. Connection Test
```bash
cd database
python scripts/health_check.py
```

#### 2. Record Count Verification
```sql
-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    (SELECT COUNT(*) FROM fields) AS fields_count,
    (SELECT COUNT(*) FROM scans) AS scans_count;
```

#### 3. Spatial Data Validation
```sql
-- Verify all geometries are valid
SELECT COUNT(*) as invalid_fields
FROM fields
WHERE NOT ST_IsValid(boundary);

SELECT COUNT(*) as invalid_scans
FROM scans
WHERE NOT ST_IsValid(location);

-- Should return 0 for both
```

#### 4. Foreign Key Integrity
```sql
-- Check for orphaned scans (should be 0)
SELECT COUNT(*) 
FROM scans s
WHERE NOT EXISTS (SELECT 1 FROM fields f WHERE f.id = s.field_id);
```

#### 5. Run Full Validation
```bash
python scripts/validate_database.py
```

---

## Recovery Time Objectives (RTO)

| Scenario | RTO Target | Actual Expected |
|----------|-----------|----------------|
| Dashboard Backup Restore | 30 min | 15-30 min |
| Point-in-Time Recovery | 45 min | 20-40 min |
| Manual Backup Restore | 60 min | 30-60 min |
| Selective Table Restore | 20 min | 10-20 min |
| Storage File Recovery | 120 min | 60-180 min |

## Recovery Point Objectives (RPO)

| Backup Method | RPO Target | Data Loss Window |
|---------------|-----------|------------------|
| Daily Backups | 24 hours | Up to 24 hours |
| PITR (Pro+) | 1 second | Minimal (seconds) |
| Manual Backups | Varies | Since last manual backup |

---

## Best Practices

### DO ✅
- Enable automatic daily backups
- Enable PITR for production (if on Pro plan)
- Test restore procedures quarterly
- Keep at least 3 manual backups of production data
- Store backups in multiple locations (off-site)
- Document backup and restore procedures
- Verify backup integrity regularly
- Monitor backup job success/failure

### DON'T ❌
- Rely solely on automatic backups for critical data
- Store backups only in same region as primary database
- Wait until disaster to test restore procedures
- Delete old backups without verifying new ones work
- Forget to backup storage buckets separately
- Share backup files via insecure channels
- Commit backup files with sensitive data to Git

---

## Backup Storage Recommendations

### Local Development
```
Location: ./backups/
Retention: 7 days
Frequency: Before major changes
```

### Production
```
Primary: Supabase automatic backups (7-30 days)
Secondary: Manual backups to S3/Cloud Storage (90 days)
Tertiary: Monthly archives (1 year+)
```

### Folder Structure
```
backups/
├── schema/
│   ├── schema_20260212_143000.sql
│   └── schema_20260211_143000.sql
├── full/
│   ├── full_20260212_143000.sql.gz
│   └── full_20260211_143000.sql.gz
├── data/
│   └── data_20260212_143000.sql
└── storage/
    ├── leaf-scans_20260212.tar.gz
    └── leaf-thumbnails_20260212.tar.gz
```

---

## Monitoring and Alerts

### What to Monitor
1. ✅ Backup job completion status
2. ✅ Backup file size (should be consistent)
3. ✅ Last successful backup timestamp
4. ✅ Available disk space for backups
5. ✅ PITR status (if enabled)

### Alert Thresholds
- ⚠️ Backup older than 48 hours
- ⚠️ Backup size changed by >50%
- ⚠️ Backup job failed
- ⚠️ PITR disabled unexpectedly
- ⚠️ Storage space <20% free

---

## Emergency Contacts

### In Case of Data Loss
1. **Stop all write operations immediately**
2. **Do not attempt fixes without backup**
3. **Contact Supabase support** (if on paid plan)
4. **Follow recovery procedures** (this document)
5. **Document incident** (what happened, when, what was lost)

### Supabase Support
- Dashboard: Support tab in project settings
- Email: support@supabase.io
- Discord: https://discord.supabase.com

---

## Appendix: Backup Commands Reference

### pg_dump Commands

#### Schema Only
```bash
pg_dump -h db.oluudlrdyevturvbrhvq.supabase.co \
        -U postgres \
        -d postgres \
        --schema-only \
        --no-owner \
        --no-acl \
        -f schema_backup.sql
```

#### Full Backup
```bash
pg_dump -h db.oluudlrdyevturvbrhvq.supabase.co \
        -U postgres \
        -d postgres \
        --no-owner \
        --no-acl \
        -f full_backup.sql
```

#### Compressed Backup
```bash
pg_dump -h db.oluudlrdyevturvbrhvq.supabase.co \
        -U postgres \
        -d postgres \
        --no-owner \
        --no-acl \
        -Fc \
        -f full_backup.dump
```

#### Data Only
```bash
pg_dump -h db.oluudlrdyevturvbrhvq.supabase.co \
        -U postgres \
        -d postgres \
        --data-only \
        --no-owner \
        --no-acl \
        -f data_backup.sql
```

### psql Restore Commands

#### From SQL File
```bash
psql -h db.oluudlrdyevturvbrhvq.supabase.co \
     -U postgres \
     -d postgres \
     -f backup.sql
```

#### From Compressed Dump
```bash
pg_restore -h db.oluudlrdyevturvbrhvq.supabase.co \
           -U postgres \
           -d postgres \
           -v backup.dump
```

---

## Testing Schedule

### Quarterly (Every 3 Months)
- [ ] Full restore test to temporary database
- [ ] Verify all data integrity
- [ ] Measure actual RTO vs target
- [ ] Update procedures if needed

### Monthly
- [ ] Verify automatic backups are running
- [ ] Check backup file sizes
- [ ] Review backup retention settings

### Weekly
- [ ] Monitor backup job success
- [ ] Verify backup storage availability
