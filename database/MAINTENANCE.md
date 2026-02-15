# 🔧 Database Maintenance Guide

**Version:** 1.0  
**Last Updated:** February 13, 2026  
**Owner:** Database Team

## 📋 Overview

This guide covers routine maintenance procedures for the NutriPlot database to ensure optimal performance, reliability, and data integrity.

---

## Quick Reference

### Daily Tasks (Automated)
- ✅ Automatic backups (Supabase)
- ✅ Health monitoring

### Weekly Tasks
```bash
# Run health monitor
python scripts/monitor.py

# Review slow queries
python scripts/maintenance.py --bloat

# Create manual backup
python scripts/backup.py --output backups/weekly/
```

### Monthly Tasks
```bash
# Full maintenance
python scripts/maintenance.py --vacuum --analyze

# Cleanup old deleted records (30+ days)
python scripts/maintenance.py --cleanup --days 30 --no-dry-run

# Test backup restore
# (See DISASTER_RECOVERY.md)
```

### Quarterly Tasks
- Disaster recovery drill
- Security audit review
- Performance benchmarking

---

## 🔍 Monitoring

### Health Checks

**Monitor database health:**
```bash
# Full report
python scripts/monitor.py

# Brief summary
python scripts/monitor.py --brief

# JSON output (for automation)
python scripts/monitor.py --json

# Show only alerts
python scripts/monitor.py --alert
```

**What it checks:**
- ✅ Connection counts and states
- ✅ Table health (dead tuples, bloat)
- ✅ Slow running queries
- ✅ Cache hit rate
- ✅ Database size
- ✅ Index usage

**Alert thresholds:**
- Connections > 20
- Dead tuples > 15%
- Query time > 10 seconds
- Cache hit rate < 90%

### Automated Monitoring

**Set up scheduled monitoring (Windows Task Scheduler):**
```powershell
# Create task to run hourly
$action = New-ScheduledTaskAction -Execute "python" -Argument "C:\path\to\scripts\monitor.py --alert"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
Register-ScheduledTask -Action $action -Trigger $trigger -TaskName "NutriPlot-DB-Monitor"
```

**Set up scheduled monitoring (Linux/Mac cron):**
```bash
# Add to crontab (runs hourly)
0 * * * * cd /path/to/database && python scripts/monitor.py --alert >> logs/monitor.log 2>&1
```

---

## 🧹 Routine Maintenance

### VACUUM

**What it does:**
- Reclaims storage occupied by dead tuples
- Updates table statistics for query planner
- Prevents transaction ID wraparound

**When to run:**
- Tables with > 15% dead tuples
- After bulk deletes
- Before major releases

**Commands:**
```bash
# Standard VACUUM (safe, fast)
python scripts/maintenance.py --vacuum

# VACUUM FULL (locks tables, slower, more thorough)
python scripts/maintenance.py --full
```

**Expected behavior:**
- VACUUM: Takes seconds, no table locks
- VACUUM FULL: Takes minutes, locks tables

### ANALYZE

**What it does:**
- Updates query planner statistics
- Improves query performance

**When to run:**
- After bulk inserts/updates
- When query plans seem suboptimal
- Weekly as routine maintenance

**Commands:**
```bash
# ANALYZE all tables
python scripts/maintenance.py --analyze

# Combined with VACUUM
python scripts/maintenance.py --vacuum --analyze
```

### REINDEX

**What it does:**
- Rebuilds all indexes
- Fixes index bloat
- Removes index corruption

**When to run:**
- Index corruption suspected
- After major data changes
- Quarterly as routine maintenance

**Commands:**
```bash
# REINDEX all tables (requires confirmation)
python scripts/maintenance.py --reindex
```

**⚠️ WARNING:** REINDEX locks tables during operation

### Check Bloat

**What it does:**
- Analyzes table and index bloat
- Identifies need for VACUUM

**When to run:**
- Weekly as routine check
- When performance degrades
- Before maintenance decisions

**Commands:**
```bash
# Check for bloat
python scripts/maintenance.py --bloat
```

**What to look for:**
- Dead tuples > 10%: Consider VACUUM
- Dead tuples > 20%: Run VACUUM immediately
- Dead tuples > 50%: Consider VACUUM FULL

### Cleanup Deleted Records

**What it does:**
- Permanently removes soft-deleted records
- Reclaims storage space

**When to run:**
- Monthly (30-day retention)
- Before VACUUM FULL
- When storage is constrained

**Commands:**
```bash
# Dry-run (see what would be deleted)
python scripts/maintenance.py --cleanup --days 30

# Actually delete
python scripts/maintenance.py --cleanup --days 30 --no-dry-run
```

**Retention policy:**
- Default: 30 days
- Production: Consider 90 days
- Compliance: Check requirements

---

## 💾 Backup & Recovery

### Create Backups

**Full backup:**
```bash
# Complete database (schema + data)
python scripts/backup.py --output backups/

# Output: backups/backup_20260213_120000.sql
```

**Schema only:**
```bash
# Just structure, no data
python scripts/backup.py --output backups/ --schema-only

# Output: backups/schema_20260213_120000.sql
```

**Data only:**
```bash
# Just data, no structure
python scripts/backup.py --output backups/ --data-only

# Output: backups/data_20260213_120000.sql
```

**Specific tables:**
```bash
# Backup only fields and scans
python scripts/backup.py --output backups/ --tables fields scans
```

### Manage Backups

**List backups:**
```bash
python scripts/backup.py --list backups/
```

**Verify backup:**
```bash
python scripts/backup.py --verify backups/backup_20260213_120000.sql
```

**Restore instructions:**
```bash
python scripts/backup.py --restore-info
```

### Backup Schedule

| Type | Frequency | Command |
|------|-----------|---------|
| Automatic | Daily | Via Supabase |
| Manual | Weekly | `backup.py --output backups/weekly/` |
| Pre-deploy | Before each | `backup.py --output backups/deploys/` |
| Monthly | 1st of month | `backup.py --output backups/monthly/` |

### Storage Management

**Organize backups:**
```
backups/
├── weekly/          # 4-week retention
├── monthly/         # 12-month retention
├── deploys/         # 1-month retention
├── emergency/       # Keep until resolved
└── test/           # Delete after verification
```

**Clean old backups:**
```powershell
# Windows - Keep last 30 days
Get-ChildItem backups/weekly -Filter *.sql | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-30)} | Remove-Item

# Linux/Mac - Keep last 30 days
find backups/weekly -name "*.sql" -mtime +30 -delete
```

---

## 🔒 Security Maintenance

### Weekly Security Audit

```bash
# Run comprehensive security audit
python scripts/security_audit.py
```

**Review:**
- ✅ RLS policies active
- ✅ SSL/TLS enforced
- ✅ No hardcoded credentials
- ✅ Indexes present
- ✅ Constraints active

### Quarterly Credential Rotation

**See:** [SECURITY.md](SECURITY.md) - Credential Rotation section

**Steps:**
1. Create backup
2. Generate new credentials
3. Update all services
4. Verify functionality
5. Revoke old credentials
6. Document changes

### Access Review

**Monthly review:**
```sql
-- List all active sessions
SELECT 
    usename,
    application_name,
    client_addr,
    state,
    query_start
FROM pg_stat_activity
WHERE datname = current_database()
ORDER BY query_start;
```

**Quarterly review:**
- Review RLS policies
- Check user permissions
- Audit access logs
- Update security documentation

---

## 📊 Performance Optimization

### Query Performance

**Identify slow queries:**
```bash
# Check current slow queries
python scripts/monitor.py --alert
```

**Analyze specific query:**
```sql
-- Add EXPLAIN ANALYZE to your query
EXPLAIN ANALYZE
SELECT * FROM scans WHERE field_id = 'uuid' AND deleted_at IS NULL;
```

**Common optimizations:**
- Add indexes on frequently queried columns
- Use appropriate WHERE clauses
- Avoid SELECT *
- Use pagination for large results

### Index Management

**Check index usage:**
```bash
python scripts/monitor.py | grep -A 10 "Indexes"
```

**Unused indexes:**
```sql
-- Find indexes never used
SELECT 
    schemaname,
    relname as table,
    indexrelname as index,
    idx_scan,
    pg_size_pretty(pg_relation_size(indexrelid)) as size
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
AND idx_scan = 0
ORDER BY pg_relation_size(indexrelid) DESC;
```

**Consider dropping unused indexes** (saves storage and write overhead)

### Connection Pool

**Monitor connections:**
```bash
python scripts/maintenance.py --stats
```

**Optimize pool settings:**
```python
# In backend config
SQLALCHEMY_POOL_SIZE = 10
SQLALCHEMY_MAX_OVERFLOW = 20
SQLALCHEMY_POOL_TIMEOUT = 30
SQLALCHEMY_POOL_RECYCLE = 3600
```

---

## 🚨 Troubleshooting

### High Connection Count

**Symptom:** > 20 active connections

**Causes:**
- Connection leaks (not closed)
- Connection pool misconfiguration
- Traffic spike

**Resolution:**
```bash
# Check connections
python scripts/maintenance.py --stats

# Identify problematic queries
SELECT * FROM pg_stat_activity WHERE state = 'idle in transaction';

# Kill stuck connection (if needed)
SELECT pg_terminate_backend(pid) WHERE pid = <pid>;
```

### High Dead Tuple Percentage

**Symptom:** > 15% dead tuples

**Causes:**
- Autovacuum not keeping up
- Long-running transactions
- Bulk deletes

**Resolution:**
```bash
# Check bloat
python scripts/maintenance.py --bloat

# Run VACUUM
python scripts/maintenance.py --vacuum

# If severe (>50%), consider VACUUM FULL
python scripts/maintenance.py --full
```

### Slow Queries

**Symptom:** Queries taking > 10 seconds

**Causes:**
- Missing indexes
- Inefficient query
- Table bloat
- Outdated statistics

**Resolution:**
```bash
# Update statistics
python scripts/maintenance.py --analyze

# Check for bloat
python scripts/maintenance.py --bloat

# Review query with EXPLAIN
EXPLAIN ANALYZE <your_query>;
```

### Low Cache Hit Rate

**Symptom:** < 90% cache hit rate

**Causes:**
- Insufficient shared_buffers
- Working set larger than cache
- Sequential scans

**Resolution:**
- Review query patterns
- Add missing indexes
- Increase Supabase plan (for more RAM)

### Database Size Growing Rapidly

**Symptom:** Unexpected storage growth

**Causes:**
- Not cleaning up deleted records
- Index bloat
- Uncompressed data

**Resolution:**
```bash
# Check size breakdown
python scripts/maintenance.py --stats

# Cleanup old deletes
python scripts/maintenance.py --cleanup --days 30 --no-dry-run

# VACUUM to reclaim space
python scripts/maintenance.py --vacuum
```

---

## 📝 Maintenance Log Template

Keep a maintenance log for tracking:

```markdown
# Maintenance Log

## 2026-02-13 - Weekly Maintenance
- [x] Health monitor check - 1 warning (alembic_version bloat)
- [x] Backup created - backup_20260213_140000.sql (15 MB)
- [x] VACUUM completed - 2.5s
- [x] ANALYZE completed - 1.8s
- [ ] Bloat check - No action needed
- Notes: All systems normal

## 2026-02-06 - Weekly Maintenance
- [x] Health monitor check - All OK
- [x] Backup created - backup_20260206_140000.sql (14 MB)
- [x] VACUUM completed - 2.1s
- [x] ANALYZE completed - 1.5s
- Notes: Database healthy

## 2026-02-01 - Monthly Maintenance
- [x] Full maintenance - VACUUM FULL + ANALYZE + REINDEX
- [x] Deleted records cleanup - 0 records removed (30+ days)
- [x] Backup verification - Passed
- [x] Security audit - All checks passed
- [x] Disaster recovery test - Passed (2.5 hours)
- Notes: Quarterly review completed
```

---

## 🔗 Related Documentation

- [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md) - Recovery procedures
- [SECURITY.md](SECURITY.md) - Security guidelines
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Initial setup
- [DEV_SETUP.md](DEV_SETUP.md) - Development environment

---

## 📞 Support

**Database Issues:**
- Check logs: `logs/`
- Run diagnostics: `python scripts/monitor.py`
- Review troubleshooting: [TROUBLESHOOTING.md](../backend/TROUBLESHOOTING.md)

**Supabase Support:**
- Dashboard: https://app.supabase.com/support
- Status: https://status.supabase.com
- Docs: https://supabase.com/docs

---

## ✅ Maintenance Checklist

### Daily (Automated)
- [ ] Automatic backup completed
- [ ] Health monitor clean

### Weekly
- [ ] Manual health check
- [ ] Review alerts
- [ ] Create backup
- [ ] Review slow queries

### Monthly
- [ ] VACUUM + ANALYZE
- [ ] Cleanup old deletes
- [ ] Security audit
- [ ] Review access logs
- [ ] Backup verification

### Quarterly
- [ ] REINDEX tables
- [ ] Disaster recovery drill
- [ ] Performance review
- [ ] Credential rotation review
- [ ] Update documentation
