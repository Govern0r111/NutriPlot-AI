# Ongoing Maintenance Operations Guide

## Overview

This guide covers ongoing operational maintenance tasks for the NutriPlot AI database. These tasks ensure optimal performance, reliability, and security of the production database system.

## Weekly Maintenance Tasks

### Automated Weekly Checklist

Run the automated weekly maintenance checker:

```bash
# Run full weekly maintenance check
python database/scripts/weekly_maintenance.py

# Save report to specific location
python database/scripts/weekly_maintenance.py --output reports/weekly_$(date +%Y%m%d).json
```

The weekly checker performs:
- **Slow Query Analysis**: Identifies queries averaging >100ms
- **Database Growth Monitoring**: Tracks size trends
- **Schema Change Detection**: Reviews recent migrations
- **Backup Verification**: Checks backup age and size
- **Storage Usage**: Monitors scan count and storage estimates
- **Query Performance**: Reviews benchmark results
- **Connection Pool**: Checks utilization

### Manual Review Tasks

#### 1. Review Slow Query Log

**Frequency**: Weekly  
**Estimated Time**: 15-30 minutes

**Process**:
```bash
# Run weekly maintenance check (includes slow query analysis)
python database/scripts/weekly_maintenance.py

# Review the report
cat database/data/maintenance_report_latest.json | jq '.checks.slow_queries'
```

**Actions**:
- Identify queries with >500ms average execution time
- Check if queries use appropriate indexes (`EXPLAIN ANALYZE`)
- Add missing indexes if needed
- Refactor inefficient query patterns
- Document optimizations in maintenance log

**Thresholds**:
- ✅ **Good**: All queries <100ms average
- ⚠️ **Warning**: Queries 100-500ms average
- 🔴 **Critical**: Queries >500ms average

#### 2. Monitor Database Size Growth

**Frequency**: Weekly  
**Estimated Time**: 10 minutes

**Process**:
```bash
# Check database size
python database/scripts/monitor.py | grep "Database Size"

# Review growth trends from weekly reports
```

**Actions**:
- Track week-over-week growth rate
- Identify largest tables (scans, fields)
- Review data retention policies
- Plan archiving if growth is high
- Estimate storage costs

**Thresholds**:
- ✅ **Normal**: <1GB, <10% weekly growth
- ⚠️ **Monitor**: 1-5GB, 10-20% weekly growth
- 🔴 **Action Required**: >5GB, >20% weekly growth

**Optimization Actions**:
```bash
# If database is large, consider cleanup
python database/scripts/maintenance.py cleanup --days 90 --no-dry-run

# Export and archive old data
python database/scripts/export_data.py --type scans --format csv --output archive/scans_archive.csv
```

#### 3. Update Documentation with Schema Changes

**Frequency**: After each schema change  
**Estimated Time**: 15-30 minutes per change

**Process**:
1. Review recent migrations:
   ```bash
   alembic history -r-5:
   ```

2. Update affected documentation:
   - [BACKEND_INTEGRATION_GUIDE.md](BACKEND_INTEGRATION_GUIDE.md) - Update schema section
   - [database/README.md](README.md) - Update ERD if needed
   - [SETUP_GUIDE.md](SETUP_GUIDE.md) - Update setup instructions

3. Update SQLAlchemy models in documentation

4. Notify backend team of changes

**Checklist**:
- [ ] Schema diagram updated
- [ ] Field/constraint documentation updated
- [ ] Example queries updated
- [ ] Backend team notified
- [ ] Migration tested on development

#### 4. Coordinate Schema Migrations with Backend Team

**Frequency**: Before each migration  
**Estimated Time**: 30-60 minutes

**Process**:
1. **Pre-Migration Meeting**
   - Review proposed schema changes
   - Discuss impact on API endpoints
   - Plan migration timing
   - Agree on rollback procedures

2. **Migration Preparation**
   ```bash
   # Create migration
   alembic revision --autogenerate -m "Description"
   
   # Test locally
   alembic upgrade head
   alembic downgrade -1
   alembic upgrade head
   ```

3. **Backend Review**
   - Share migration file with backend team
   - Review SQL changes
   - Update ORM models
   - Test with backend locally

4. **Deployment Coordination**
   - Schedule migration window
   - Create backup before migration
   - Apply migration
   - Verify backend compatibility
   - Monitor for issues

**Coordination Checklist**:
- [ ] Migration tested locally
- [ ] Backend team reviewed changes
- [ ] ORM models updated
- [ ] Deployment time scheduled
- [ ] Backup created
- [ ] Rollback plan documented
- [ ] Post-migration verification completed

---

## Daily/Automated Monitoring

### 1. Monitor Backup Success/Failure

**Frequency**: Daily (automated)  
**Tool**: Supabase Dashboard + Custom Scripts

**Setup Automated Monitoring**:

Create a daily backup job (example using cron):
```bash
# Add to crontab (crontab -e)
0 2 * * * cd /path/to/NutriPlot-AI && python database/scripts/backup.py --output backups/daily/
```

**Monitoring Script**:
```bash
# Check latest backup age
python database/scripts/weekly_maintenance.py | grep "Latest backup"

# Verify backup integrity
python database/scripts/backup.py --verify backups/daily/backup_latest.sql
```

**Alert Thresholds**:
- ✅ **Good**: Backup <24 hours old
- ⚠️ **Warning**: Backup 24-48 hours old
- 🔴 **Critical**: Backup >48 hours old or missing

**Actions on Failure**:
1. Check disk space
2. Review backup log for errors
3. Create manual backup immediately
4. Investigate root cause
5. Document incident

### 2. Monitor Storage Usage and Costs

**Frequency**: Daily (automated)  
**Tool**: Supabase Dashboard

**Metrics to Track**:
- Total storage used (GB)
- Storage growth rate (MB/day)
- Estimated monthly cost
- Number of files (scans + thumbnails)

**Access Metrics**:
1. Log into Supabase Dashboard: https://app.supabase.com
2. Navigate to Storage → leaf-scans bucket
3. View usage statistics

**Thresholds**:
- ✅ **Normal**: <10GB, <$5/month
- ⚠️ **Monitor**: 10-50GB, $5-25/month
- 🔴 **Action Required**: >50GB, >$25/month

**Cost Optimization Actions**:
```bash
# Cleanup soft-deleted scans older than 30 days
python database/scripts/maintenance.py cleanup --days 30 --no-dry-run

# Archive and delete old scans
python database/scripts/export_data.py --type scans --format csv --output archive/
# Then delete from database after verification
```

### 3. Monitor Query Performance Trends

**Frequency**: Daily (automated)  
**Tool**: pg_stat_statements + Custom Monitoring

**Setup**:
```sql
-- Enable pg_stat_statements (if not already enabled)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Reset statistics (start fresh tracking)
SELECT pg_stat_statements_reset();
```

**Daily Check**:
```bash
# Run monitor script
python database/scripts/monitor.py

# Check for slow queries
python database/scripts/weekly_maintenance.py | grep -A 10 "Checking Slow Queries"
```

**Performance Dashboard**:
```sql
-- Top 10 slowest queries (average time)
SELECT 
    query,
    calls,
    ROUND(mean_exec_time::numeric, 2) as avg_ms,
    ROUND(total_exec_time::numeric, 2) as total_ms
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;

-- Most frequently called queries
SELECT 
    query,
    calls,
    ROUND(mean_exec_time::numeric, 2) as avg_ms
FROM pg_stat_statements
ORDER BY calls DESC
LIMIT 10;
```

**Alert Conditions**:
- Query average >500ms: Immediate review
- Query average >200ms: Schedule optimization
- >50 queries with >100ms avg: Performance audit needed

### 4. Monitor Connection Pool Saturation

**Frequency**: Continuous (real-time alerts)  
**Tool**: Monitor script + Alerting

**Real-Time Monitoring**:
```bash
# Current connection status
python database/scripts/monitor.py --brief

# Detailed connection analysis
psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
SELECT 
    COUNT(*) as total,
    COUNT(CASE WHEN state = 'active' THEN 1 END) as active,
    COUNT(CASE WHEN state = 'idle' THEN 1 END) as idle,
    MAX(EXTRACT(EPOCH FROM (NOW() - query_start))) as longest_query_sec
FROM pg_stat_activity
WHERE datname = current_database();
"
```

**Thresholds (for Supabase default: 60 max connections)**:
- ✅ **Healthy**: <30 connections (<50% utilization)
- ⚠️ **Monitor**: 30-45 connections (50-75% utilization)
- 🔴 **Critical**: >45 connections (>75% utilization)

**Actions on High Utilization**:
1. Identify long-running queries:
   ```sql
   SELECT pid, usename, state, query, now() - query_start as duration
   FROM pg_stat_activity
   WHERE state = 'active'
   ORDER BY duration DESC;
   ```

2. Kill problematic queries (if necessary):
   ```sql
   SELECT pg_terminate_backend(pid)
   FROM pg_stat_activity
   WHERE state = 'active' 
     AND now() - query_start > interval '5 minutes';
   ```

3. Review application connection pooling settings
4. Increase max_connections if consistently high (requires Supabase plan upgrade)

---

## Monthly Maintenance Tasks

### 1. Performance Benchmarking

**Frequency**: Monthly  
**Estimated Time**: 30 minutes

```bash
# Run comprehensive benchmark
python database/scripts/benchmark.py

# Compare with previous month
diff database/data/benchmark_results_previous.json database/data/benchmark_results_current.json
```

**Review**:
- Query performance trends
- Spatial query performance
- Index effectiveness
- Database growth impact

### 2. Security Audit

**Frequency**: Monthly  
**Estimated Time**: 45 minutes

```bash
# Run security audit
python database/scripts/security_audit.py

# Review findings
cat security_audit_results.txt
```

**Check**:
- RLS policies still effective
- No unauthorized access patterns
- SSL/TLS enforced
- Password policies current
- Service key security

### 3. Index Maintenance

**Frequency**: Monthly  
**Estimated Time**: 15 minutes

```bash
# Check index bloat
python database/scripts/maintenance.py check-bloat

# Reindex if bloated
python database/scripts/maintenance.py reindex
```

### 4. Data Retention Review

**Frequency**: Monthly  
**Estimated Time**: 30 minutes

**Review**:
- Soft-deleted records older than retention period
- Old scan data (>1 year)
- Storage file cleanup
- Archive requirements

**Actions**:
```bash
# Review soft-deleted data
psql -h $DB_HOST -U $DB_USER -c "
SELECT 
    'fields' as table_name,
    COUNT(*) as deleted_count,
    MIN(deleted_at) as oldest_delete
FROM fields
WHERE deleted_at IS NOT NULL
UNION ALL
SELECT 
    'scans',
    COUNT(*),
    MIN(deleted_at)
FROM scans
WHERE deleted_at IS NOT NULL;
"

# Cleanup after review
python database/scripts/maintenance.py cleanup --days 90 --no-dry-run
```

---

## Quarterly Maintenance Tasks

### 1. Capacity Planning Review

**Frequency**: Quarterly  
**Estimated Time**: 2 hours

**Review**:
- Database size growth trends
- Storage usage trends
- Query performance trends
- Connection pool usage trends
- Cost projections

**Planning**:
- Estimate next quarter growth
- Plan infrastructure upgrades if needed
- Review Supabase plan limits
- Budget for increased usage

### 2. Disaster Recovery Testing

**Frequency**: Quarterly  
**Estimated Time**: 3-4 hours

```bash
# Create test backup
python database/scripts/backup.py --output test_backups/

# Restore to test database
# Follow DISASTER_RECOVERY.md procedures

# Verify data integrity
python database/scripts/verify_test_data.py
```

**Test Scenarios**:
- Full database restore
- Point-in-time recovery
- Table-level restore
- Verify RTO/RPO targets

### 3. Documentation Review

**Frequency**: Quarterly  
**Estimated Time**: 2 hours

**Review and Update**:
- [ ] SETUP_GUIDE.md
- [ ] BACKEND_INTEGRATION_GUIDE.md
- [ ] MAINTENANCE.md
- [ ] DISASTER_RECOVERY.md
- [ ] PERFORMANCE_BENCHMARKING.md
- [ ] SECURITY.md
- [ ] DATABASE_GROWTH_TRENDS.md

---

## Alert Configuration

### Critical Alerts (Immediate Response)

1. **Database Unavailable**
   - Threshold: Cannot connect
   - Action: Check Supabase status, investigate immediately
   - Notification: Email + SMS

2. **Connection Pool >90% Saturation**
   - Threshold: >54 connections (of 60)
   - Action: Kill long-running queries, investigate
   - Notification: Email

3. **Query Running >5 Minutes**
   - Threshold: Single query >300 seconds
   - Action: Review and potentially kill query
   - Notification: Email

4. **Backup Failed/Missing**
   - Threshold: Latest backup >48 hours old
   - Action: Create manual backup, investigate
   - Notification: Email + SMS

### Warning Alerts (Review Within 24 Hours)

1. **Slow Query Detected**
   - Threshold: Query average >500ms
   - Action: Schedule optimization
   - Notification: Email

2. **Database Size >1GB**
   - Threshold: Total size exceeds 1GB
   - Action: Review data retention
   - Notification: Email (weekly summary)

3. **Connection Pool >70% Saturation**
   - Threshold: >42 connections
   - Action: Monitor and plan optimization
   - Notification: Email

4. **Storage >10GB**
   - Threshold: Total storage exceeds 10GB
   - Action: Review cleanup procedures
   - Notification: Email (weekly summary)

---

## Maintenance Schedule

### Daily (Automated)
- ✅ Automated backups (2:00 AM)
- ✅ Connection pool monitoring
- ✅ Storage usage tracking
- ✅ Critical error alerts

### Weekly (Manual - Friday)
- ⏰ Run weekly maintenance check
- ⏰ Review slow query log
- ⏰ Monitor database growth
- ⏰ Update documentation if schema changed
- ⏰ Review backup status

### Monthly (Manual - First Monday)
- ⏰ Run performance benchmark
- ⏰ Security audit
- ⏰ Index maintenance
- ⏰ Data retention review

### Quarterly (Manual - First Week)
- ⏰ Capacity planning review
- ⏰ Disaster recovery testing
- ⏰ Documentation review
- ⏰ Cost optimization review

---

## Maintenance Log Template

Keep a maintenance log for tracking:

```markdown
# Database Maintenance Log

## [YYYY-MM-DD] Weekly Maintenance

**Performed by**: [Name]
**Duration**: [X minutes]

### Checks Completed
- [ ] Slow query review
- [ ] Database growth check
- [ ] Backup verification
- [ ] Storage usage check

### Findings
- Finding 1: [Description]
- Finding 2: [Description]

### Actions Taken
- Action 1: [Description]
- Action 2: [Description]

### Follow-up Required
- [ ] Follow-up item 1
- [ ] Follow-up item 2

### Next Review Date
[YYYY-MM-DD]
```

---

## Tools and Scripts

### Available Maintenance Scripts

```bash
# Weekly maintenance check
database/scripts/weekly_maintenance.py

# Daily health monitoring
database/scripts/monitor.py

# Database maintenance operations
database/scripts/maintenance.py

# Backup operations
database/scripts/backup.py

# Security audit
database/scripts/security_audit.py

# Performance benchmarking
database/scripts/benchmark.py

# Data import/export
database/scripts/import_data.py
database/scripts/export_data.py
```

### Quick Reference Commands

```bash
# Health check
python database/scripts/monitor.py --brief

# Weekly maintenance
python database/scripts/weekly_maintenance.py

# Create backup
python database/scripts/backup.py

# Check for bloat
python database/scripts/maintenance.py check-bloat

# Cleanup old data
python database/scripts/maintenance.py cleanup --days 90 --dry-run

# Run benchmark
python database/scripts/benchmark.py --skip-generation
```

---

## Resources

- [MAINTENANCE.md](MAINTENANCE.md) - Detailed maintenance procedures
- [DISASTER_RECOVERY.md](DISASTER_RECOVERY.md) - Disaster recovery procedures
- [PERFORMANCE_BENCHMARKING.md](PERFORMANCE_BENCHMARKING.md) - Performance guidelines
- [SECURITY.md](SECURITY.md) - Security procedures
- [scripts/README.md](scripts/README.md) - Script documentation

---

## Support and Escalation

### Escalation Path

1. **Level 1**: Check documentation and run diagnostic scripts
2. **Level 2**: Review logs and contact database team
3. **Level 3**: Contact Supabase support for platform issues
4. **Level 4**: Emergency procedures (DISASTER_RECOVERY.md)

### Contact Information

- **Database Team**: [Your team contact]
- **Supabase Support**: https://supabase.com/support
- **Emergency**: Follow DISASTER_RECOVERY.md procedures

---

*Last Updated: February 13, 2026*  
*Version: 1.0*
