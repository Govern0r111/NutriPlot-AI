# Database Scripts

This directory contains scripts for database operations, maintenance, and monitoring.

## 📋 Available Scripts

### Setup & Data Management

#### `seed_data.py`
Seeds the development database with realistic test data.

```bash
# Seed database with test data
python scripts/seed_data.py
```

Creates:
- 3 test fields (different crops and soil types)
- 41 scan records with realistic deficiency distribution
- Date range: 30 days of data

#### `verify_test_data.py`
Verifies test data integrity and displays statistics.

```bash
# Verify database seeding
python scripts/verify_test_data.py
```

Shows:
- Field counts and details
- Scan distribution by deficiency type
- Severity breakdown
- Date range coverage

#### `import_data.py`
Bulk import fields and scans from CSV or JSON files.

```bash
# Import fields (dry-run)
python scripts/import_data.py --type fields --file data/fields.csv --user-id UUID --dry-run

# Import fields (live)
python scripts/import_data.py --type fields --file data/fields.json --user-id UUID

# Import scans with batch processing
python scripts/import_data.py --type scans --file data/scans.csv --user-id UUID --batch-size 500
```

Features:
- CSV and JSON format support
- GeoJSON geometry support
- Validation before import
- Dry-run mode
- Configurable batch sizes (50-5000)
- Error reporting

#### `export_data.py`
Export database data to CSV, JSON, or GeoJSON files.

```bash
# Export fields to CSV
python scripts/export_data.py --type fields --format csv --output fields.csv

# Export fields to GeoJSON
python scripts/export_data.py --type fields --format geojson --output fields.geojson

# Export scans for specific user
python scripts/export_data.py --type scans --format json --user-id UUID --output scans.json

# Export scans for specific field
python scripts/export_data.py --type scans --format csv --field-id UUID --output field_scans.csv
```

Features:
- Multiple format support (CSV, JSON, GeoJSON)
- Filter by user or field
- Spatial data export
- Automatic format conversion

### Maintenance & Operations

#### `maintenance.py`
Comprehensive database maintenance operations.

```bash
# Show database statistics
python scripts/maintenance.py --stats

# Check for table bloat
python scripts/maintenance.py --bloat

# Run VACUUM
python scripts/maintenance.py --vacuum

# Run ANALYZE
python scripts/maintenance.py --analyze

# Combined VACUUM + ANALYZE
python scripts/maintenance.py --vacuum --analyze

# REINDEX tables (locks tables)
python scripts/maintenance.py --reindex

# Full maintenance (VACUUM FULL + ANALYZE + REINDEX)
python scripts/maintenance.py --full

# Cleanup deleted records (dry-run)
python scripts/maintenance.py --cleanup --days 30

# Actually cleanup (removes data!)
python scripts/maintenance.py --cleanup --days 30 --no-dry-run
```

Features:
- VACUUM and ANALYZE operations
- REINDEX for index maintenance
- Bloat detection and analysis
- Cleanup of soft-deleted records
- Database statistics

### Monitoring

#### `monitor.py`
Automated health monitoring with alerts.

```bash
# Full health report
python scripts/monitor.py

# Brief summary
python scripts/monitor.py --brief

# Show only alerts
python scripts/monitor.py --alert

# JSON output (for automation)
python scripts/monitor.py --json
```

Monitors:
- Connection counts and states
- Table health (dead tuples, bloat)
- Slow running queries
- Cache hit rate
- Database size
- Index usage
- Replication status

Exit codes:
- `0`: All checks passed
- `1`: Warnings detected
- `2`: Errors detected

#### `weekly_maintenance.py`
Comprehensive weekly maintenance checker (automated operations dashboard).

```bash
# Run full weekly maintenance check
python scripts/weekly_maintenance.py

# Save report to specific location
python scripts/weekly_maintenance.py --output reports/weekly_20260213.json
```

Monitors:
- **Slow Queries**: Analyzes pg_stat_statements for queries >100ms average
- **Database Growth**: Tracks total size and table/index growth trends
- **Schema Changes**: Reviews recent Alembic migration history
- **Backup Status**: Verifies backup recency and availability
- **Storage Usage**: Estimates storage from scan counts
- **Query Performance**: Reviews benchmark results age and metrics
- **Connection Pool**: Monitors connection utilization

Features:
- Automated weekly health checks (all-in-one)
- JSON report generation with warnings and recommendations
- Color-coded console output
- Configurable thresholds for alerts
- Tracks trends over time

Output:
- Console summary with visual indicators (✓ ⚠️ ✗)
- JSON report: `database/data/maintenance_report_YYYYMMDD_HHMMSS.json`
- Actionable recommendations

See [MAINTENANCE_OPERATIONS.md](../MAINTENANCE_OPERATIONS.md) for full maintenance schedule and procedures.

Exit codes:
- `0`: All checks passed, no warnings
- `1`: Warnings detected (review recommended)
- `2`: Errors detected (action required)

### Backup & Recovery

#### `backup.py`
Creates database backups for disaster recovery.

```bash
# Full backup (schema + data)
python scripts/backup.py --output backups/

# Schema only
python scripts/backup.py --output backups/ --schema-only

# Data only
python scripts/backup.py --output backups/ --data-only

# Specific tables
python scripts/backup.py --output backups/ --tables fields scans

# List available backups
python scripts/backup.py --list backups/

# Verify backup integrity
python scripts/backup.py --verify backups/backup_20260213_120000.sql

# Show restore instructions
python scripts/backup.py --restore-info
```

Features:
- Full and partial backups
- Schema-only and data-only modes
- Backup verification
- Restore instructions
- Automatic timestamping

**Requirements:** PostgreSQL client tools (`pg_dump` and `psql`)
- Windows: https://www.postgresql.org/download/windows/
- macOS: `brew install postgresql`
- Linux: `sudo apt-get install postgresql-client`

### Security

#### `security_audit.py`
Comprehensive security configuration audit.

```bash
# Run full security audit
python scripts/security_audit.py
```

Checks:
- Row-Level Security (RLS) enabled
- RLS policies present and correct
- SSL/TLS configuration
- Data encryption at rest
- Sensitive data exposure (.env, hardcoded credentials)
- Security-relevant indexes
- Data validation constraints
- Foreign key constraints
- Database extensions

Exit codes:
- `0`: All checks passed
- `1`: Warnings detected (review recommended)
- `2`: Critical issues found

## 📅 Recommended Schedule

### Daily (Automated)
```bash
# Health monitoring
python scripts/monitor.py --alert
```

### Weekly
```bash
# Comprehensive maintenance check (recommended - all-in-one)
python scripts/weekly_maintenance.py

# Or individual checks:
# - Health check
python scripts/monitor.py

# - Bloat check
python scripts/maintenance.py --bloat

# - Manual backup
python scripts/backup.py --output backups/weekly/
```

### Monthly
```bash
# Full maintenance
python scripts/maintenance.py --vacuum --analyze

# Cleanup old deletes (30+ days)
python scripts/maintenance.py --cleanup --days 30 --no-dry-run

# Security audit
python scripts/security_audit.py

# Backup verification
python scripts/backup.py --verify backups/backup_latest.sql
```

### Quarterly
```bash
# Full maintenance with reindex
python scripts/maintenance.py --full

# Disaster recovery drill (see DISASTER_RECOVERY.md)
```

## 🔧 Configuration

All scripts use `config.py` from the parent directory for database connection settings.

Required environment variables in `.env`:
```bash
SUPABASE_DB_HOST=db.oluudlrdyevturvbrhvq.supabase.co
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=your_password
SUPABASE_DB_PORT=5432
```

## 📊 Output Examples

### Monitor Output
```
======================================================================
DATABASE HEALTH MONITOR
======================================================================
Time: 2026-02-13T14:52:34.138727+00:00
Status: OK
======================================================================

✓ Connections: OK
  Total: 6, Active: 1, Idle: 3

✓ Table Health: OK
  ✓ fields: 3 live, 0 dead (0.0%)
  ✓ scans: 41 live, 0 dead (0.0%)

✓ Slow Queries: OK
  No active queries

✓ Cache Hit Rate: OK
  Rate: 99.5%

✓ Database Size: OK
  Total: 19 MB

✓ All checks passed - database healthy
```

### Maintenance Output
```
======================================================================
VACUUM TABLES
======================================================================

VACUUMing fields...
  ✓ Completed in 0.15s

VACUUMing scans...
  ✓ Completed in 0.23s

✓ All tables vacuumed successfully
```

### Backup Output
```
======================================================================
DATABASE BACKUP
======================================================================
Host: db.oluudlrdyevturvbrhvq.supabase.co
Database: postgres
Output: backups/backup_20260213_140000.sql
======================================================================

Mode: Full backup (schema + data)
Tables: All tables

Starting backup...

✓ Backup completed successfully
  Duration: 2.45s
  File size: 15.23 MB
  Location: backups/backup_20260213_140000.sql

  Backup contents:
    Tables: 3
    Indexes: 12
    Functions: 3
    RLS Policies: 8
    Data rows: ~44
```

## 🚨 Exit Codes

All scripts follow consistent exit code conventions:

| Code | Meaning | Action |
|------|---------|--------|
| `0` | Success | Continue normally |
| `1` | Warning | Review output, may need action |
| `2` | Error | Immediate attention required |

Use in automation:
```bash
python scripts/monitor.py
if [ $? -eq 2 ]; then
    echo "Critical error - sending alert!"
    # Send alert notification
fi
```

## 📝 Logging

Scripts output to stdout/stderr. For automated runs, redirect to log files:

```bash
# Log to file
python scripts/monitor.py >> logs/monitor.log 2>&1

# Log with timestamp
python scripts/monitor.py 2>&1 | tee -a logs/monitor_$(date +%Y%m%d).log
```

## 🔗 Related Documentation

- [MAINTENANCE.md](../MAINTENANCE.md) - Comprehensive maintenance guide
- [DISASTER_RECOVERY.md](../DISASTER_RECOVERY.md) - Recovery procedures
- [SECURITY.md](../SECURITY.md) - Security guidelines
- [DEV_SETUP.md](../DEV_SETUP.md) - Development environment setup

## 💡 Tips

### Scheduling Scripts

**Windows Task Scheduler:**
```powershell
$action = New-ScheduledTaskAction -Execute "python" `
    -Argument "C:\path\to\scripts\monitor.py --alert" `
    -WorkingDirectory "C:\path\to\database"

$trigger = New-ScheduledTaskTrigger -Daily -At 9am

Register-ScheduledTask -Action $action -Trigger $trigger `
    -TaskName "NutriPlot-DB-Monitor" -Description "Daily database health check"
```

**Linux/Mac Cron:**
```bash
# Add to crontab: crontab -e
0 9 * * * cd /path/to/database && python scripts/monitor.py --alert >> logs/monitor.log 2>&1
```

### Performance

For faster execution on large databases:
- Use `--brief` flag with monitor
- Run maintenance during low-usage periods
- Use `--schema-only` for frequent backups
- Cleanup in batches (`--days 30`, then `--days 60`, etc.)

### Troubleshooting

**Script fails to connect:**
```bash
# Verify environment variables
python -c "from config import DatabaseConfig; print(DatabaseConfig().get_database_url())"
```

**Permission errors:**
```bash
# Ensure scripts are executable
chmod +x scripts/*.py

# Or run with python explicitly
python scripts/monitor.py
```

**pg_dump not found:**
- Install PostgreSQL client tools
- Add to PATH
- Use absolute path in script

## ⚠️ Safety Notes

- **Always backup before maintenance operations**
- **Test scripts on development database first**
- **VACUUM FULL and REINDEX lock tables** - run during maintenance windows
- **Cleanup with --no-dry-run is permanent** - use dry-run first
- **Restore operations are destructive** - verify backup integrity first

## 🆘 Emergency Procedures

**Database unresponsive:**
```bash
# 1. Check connections
python scripts/monitor.py --brief

# 2. Check for blocking queries
# (See DISASTER_RECOVERY.md)

# 3. Create emergency backup
python scripts/backup.py --output backups/emergency/
```

**Data corruption:**
```bash
# 1. Immediate backup of current state
python scripts/backup.py --output backups/corrupted/

# 2. Follow disaster recovery procedures
# (See DISASTER_RECOVERY.md)
```

**Security incident:**
```bash
# 1. Run security audit
python scripts/security_audit.py

# 2. Review access logs
# (See SECURITY.md)

# 3. Follow incident response procedures
# (See DISASTER_RECOVERY.md - Security Breach section)
```

## 🚀 Performance & Benchmarking

#### `benchmark.py`
Comprehensive database performance benchmarking tool.

```bash
# Run full benchmark suite (default: 10,000 fields, 100,000 scans)
python scripts/benchmark.py

# Custom dataset size
python scripts/benchmark.py --fields 5000 --scans 50000

# Generate test data only
python scripts/benchmark.py --generate-only --fields 10000 --scans 100000

# Skip data generation, use existing data
python scripts/benchmark.py --skip-generation

# Run specific benchmark category
python scripts/benchmark.py --category queries
python scripts/benchmark.py --category spatial
python scripts/benchmark.py --category indexes
```

Features:
- **Test Data Generation**: Creates large-scale datasets for realistic testing
- **Query Benchmarks**: Tests 6 common query patterns (field lists, scans, aggregations)
- **Spatial Benchmarks**: Tests PostGIS operations (distance, area, GeoJSON)
- **Index Performance**: Validates B-tree and GIST index effectiveness
- **Automated Analysis**: Generates optimization recommendations
- **Results Export**: Saves JSON results with min/max/avg/median metrics

Output:
- Console summary with query performance metrics
- JSON results file: `database/data/benchmark_results_YYYYMMDD_HHMMSS.json`
- Performance recommendations and optimization suggestions

See [PERFORMANCE_BENCHMARKING.md](../PERFORMANCE_BENCHMARKING.md) for detailed results and optimization guide.

---

For questions or issues with these scripts, refer to the comprehensive guides in the `database/` directory or contact the database team.
