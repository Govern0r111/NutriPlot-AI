# Database and Storage Monitoring Guide - NutriPlot AI

Complete monitoring setup for database performance, storage usage, and system health.

---

## Table of Contents
1. [Performance Monitoring](#performance-monitoring)
2. [Storage Monitoring](#storage-monitoring)
3. [Health Checks](#health-checks)
4. [Alerting Setup](#alerting-setup)
5. [Monitoring Scripts](#monitoring-scripts)
6. [Dashboards](#dashboards)

---

## Performance Monitoring

### Enable pg_stat_statements Extension

**Purpose:** Track execution statistics for all SQL statements

#### Step 1: Enable in Supabase Dashboard
1. Go to **Database** → **Extensions**
2. Search for `pg_stat_statements`
3. Toggle it **ON**
4. Wait for activation (30 seconds)

#### Step 2: Verify Installation
```sql
-- Run in SQL Editor
SELECT * FROM pg_available_extensions WHERE name = 'pg_stat_statements';

-- Check if it's enabled
SELECT * FROM pg_extension WHERE extname = 'pg_stat_statements';
```

#### Step 3: Query Statistics
```sql
-- View top 10 slowest queries
SELECT 
    queryid,
    query,
    calls,
    total_exec_time,
    mean_exec_time,
    max_exec_time,
    stddev_exec_time,
    rows
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;
```

### Monitor Slow Queries

#### What to Monitor
- Queries taking >1000ms (1 second)
- Queries with high call frequency
- Queries not using indexes
- N+1 query patterns

#### Slow Query Script
```bash
python scripts/monitor_performance.py --slow-queries --threshold 1000
```

#### Expected Results
```
Top Slow Queries:
1. SELECT * FROM scans WHERE field_id = ... [1245ms, 342 calls]
2. SELECT ST_Area(boundary) FROM fields ... [890ms, 156 calls]
```

### Monitor Database Size Growth

#### Check Current Size
```sql
-- Total database size
SELECT 
    pg_size_pretty(pg_database_size(current_database())) as database_size;

-- Table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    pg_total_relation_size(schemaname||'.'||tablename) AS size_bytes
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

#### Growth Tracking Script
```bash
python scripts/monitor_performance.py --database-size
```

#### Expected Growth Rates
```
Initial (empty): 1-5 MB
With 100 fields: 5-10 MB
With 1,000 scans: 20-50 MB
With 10,000 scans: 200-500 MB
```

### Monitor Connection Count

#### Current Connections
```sql
SELECT 
    count(*) as total_connections,
    count(*) FILTER (WHERE state = 'active') as active,
    count(*) FILTER (WHERE state = 'idle') as idle,
    count(*) FILTER (WHERE state = 'idle in transaction') as idle_in_transaction
FROM pg_stat_activity
WHERE datname = current_database();
```

#### Connection Limits
- **Free tier**: 60 connections
- **Pro tier**: 200 connections
- **Warning threshold**: 80% of limit
- **Critical threshold**: 95% of limit

#### Monitor Script
```bash
python scripts/monitor_performance.py --connections
```

### Query Performance Benchmarks

#### Target Response Times
| Query Type | Target | Warning | Critical |
|-----------|--------|---------|----------|
| Single record lookup | <10ms | >50ms | >100ms |
| List queries (paginated) | <50ms | >200ms | >500ms |
| Spatial queries | <100ms | >500ms | >1000ms |
| Aggregation queries | <200ms | >1000ms | >2000ms |

#### Benchmark Script
```bash
python scripts/monitor_performance.py --benchmark
```

---

## Storage Monitoring

### Monitor Storage Bucket Sizes

#### Via Supabase Dashboard
1. Go to **Storage**
2. Click on each bucket
3. View **Bucket Size** in header

#### Via API Script
```bash
python scripts/monitor_storage.py --bucket-sizes
```

#### Expected Sizes
```
leaf-scans:
- 100 scans: 200-500 MB
- 1,000 scans: 2-5 GB
- 10,000 scans: 20-50 GB

leaf-thumbnails:
- 100 thumbnails: 20-50 MB
- 1,000 thumbnails: 200-500 MB
- 10,000 thumbnails: 2-5 GB
```

### Storage Quota Limits

#### Free Tier
- **Total Storage**: 1 GB
- **Bandwidth**: 2 GB/month

#### Pro Tier
- **Total Storage**: 100 GB (+ $0.021/GB extra)
- **Bandwidth**: 200 GB/month (+ $0.09/GB extra)

#### Alert Thresholds
- ⚠️ Warning: 80% of quota
- 🚨 Critical: 95% of quota

### Monitor Upload/Download Rates

#### Track Operations
```bash
python scripts/monitor_storage.py --activity
```

#### Metrics to Track
- Uploads per hour
- Downloads per hour
- Failed uploads
- Average file size
- Total bandwidth used

### Storage Cost Tracking

#### Calculate Monthly Costs
```bash
python scripts/monitor_storage.py --costs
```

#### Cost Breakdown
```
Storage (Pro Tier):
- Base: $25/month (includes 100 GB)
- Additional: $0.021/GB/month

Bandwidth:
- Base: Included (200 GB)
- Additional: $0.09/GB

Example:
- 150 GB storage: $25 + (50 × $0.021) = $26.05/month
- 250 GB bandwidth: (50 × $0.09) = $4.50/month
- Total: $30.55/month
```

---

## Health Checks

### Database Health Check

**Already Implemented:** `scripts/health_check.py`

#### Run Health Check
```bash
cd database
python scripts/health_check.py
```

#### Checks Performed
1. ✅ Database connection
2. ✅ PostGIS extension
3. ✅ Tables exist
4. ✅ Indexes present
5. ✅ RLS policies active
6. ✅ Database functions

#### Expected Output
```
Database Health Check
=====================
✓ Connection successful
✓ PostGIS enabled
✓ All tables present (2/2)
✓ All indexes present (14/14)
✓ RLS policies active (8/8)
✓ Database functions present (14/14)

✓ All checks passed! Database is healthy.
```

### Monitor Connection Availability

#### Continuous Monitoring
```bash
python scripts/monitor_performance.py --uptime-check --interval 60
```

#### Alert on Downtime
- Check every 60 seconds
- Alert if 3 consecutive failures
- Log all connection attempts

### Monitor Replication Lag

**Note:** Supabase handles replication automatically

#### Check Replication Status (Pro tier only)
```sql
-- View replication slots
SELECT * FROM pg_replication_slots;

-- Check replication lag (if replicas exist)
SELECT 
    client_addr,
    state,
    sync_state,
    pg_wal_lsn_diff(pg_current_wal_lsn(), sent_lsn) AS lag_bytes
FROM pg_stat_replication;
```

---

## Alerting Setup

### Supabase Built-in Alerts

#### Configure in Dashboard
1. Go to **Database** → **Reports**
2. Click **Configure Alerts**
3. Enable desired alerts:
   - Database size >80%
   - Connection count >80%
   - High CPU usage
   - High memory usage

### Custom Alert Script

#### Setup Alerts
```bash
python scripts/setup_alerts.py --email your@email.com
```

#### Alert Conditions
```python
ALERT_THRESHOLDS = {
    'slow_query_ms': 1000,
    'connection_percent': 80,
    'database_size_gb': 80,
    'storage_quota_percent': 80,
    'failed_queries_per_hour': 10,
    'uptime_failures': 3
}
```

### Email Notifications

#### Configure SMTP
```bash
# In .env file
ALERT_EMAIL=your@email.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=alerts@nutriplot.ai
SMTP_PASSWORD=your-app-password
```

#### Test Alerts
```bash
python scripts/test_alerts.py
```

### Slack Integration (Optional)

#### Setup Webhook
```bash
# In .env file
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

#### Send Test Alert
```bash
python scripts/monitor_performance.py --slack-test
```

---

## Monitoring Scripts

### 1. Performance Monitor

**File:** `scripts/monitor_performance.py`

#### Basic Usage
```bash
# Full performance report
python scripts/monitor_performance.py

# Specific checks
python scripts/monitor_performance.py --slow-queries
python scripts/monitor_performance.py --connections
python scripts/monitor_performance.py --database-size
python scripts/monitor_performance.py --benchmark
```

#### Continuous Monitoring
```bash
python scripts/monitor_performance.py --continuous --interval 300
```

### 2. Storage Monitor

**File:** `scripts/monitor_storage.py`

#### Basic Usage
```bash
# Full storage report
python scripts/monitor_storage.py

# Specific checks
python scripts/monitor_storage.py --bucket-sizes
python scripts/monitor_storage.py --activity
python scripts/monitor_storage.py --costs
```

#### Export Report
```bash
python scripts/monitor_storage.py --export report_$(date +%Y%m%d).json
```

### 3. Health Check

**File:** `scripts/health_check.py` (already exists)

```bash
python scripts/health_check.py
```

---

## Dashboards

### Supabase Dashboard

#### Available Metrics
1. **Database**
   - Connection count
   - Query performance
   - Database size
   - Active queries

2. **Storage**
   - Bucket sizes
   - Bandwidth usage
   - Request counts

3. **Reports**
   - Slow queries
   - Resource usage
   - Error logs

### Custom Monitoring Dashboard

#### Grafana Setup (Optional)

**Requirements:**
- Prometheus
- Grafana
- postgres_exporter

**Setup:**
```bash
# Install postgres_exporter
docker run -d \
  -p 9187:9187 \
  -e DATA_SOURCE_NAME="postgresql://user:pass@host:5432/postgres?sslmode=require" \
  prometheuscommunity/postgres-exporter
```

#### Metrics to Display
1. Query performance over time
2. Connection count trends
3. Database size growth
4. Storage usage trends
5. Error rate

---

## Monitoring Schedule

### Real-time (Continuous)
- ✅ Connection availability
- ✅ Active query count
- ✅ Error rate

### Every 5 Minutes
- ✅ Slow query detection
- ✅ Connection count
- ✅ CPU/Memory usage

### Hourly
- ✅ Database size
- ✅ Storage bucket sizes
- ✅ Query performance trends

### Daily
- ✅ Generate performance report
- ✅ Review slow query log
- ✅ Check storage costs
- ✅ Verify backup success

### Weekly
- ✅ Analyze performance trends
- ✅ Review alert history
- ✅ Optimize slow queries
- ✅ Update monitoring thresholds

---

## Alert Response Procedures

### High Connection Count (>80%)
1. Check for connection leaks in application
2. Review connection pooling configuration
3. Consider scaling to higher tier
4. Identify and kill idle connections

### Slow Queries (>1000ms)
1. Review query execution plan
2. Check if indexes are being used
3. Optimize query if needed
4. Add missing indexes

### Database Size Growing Rapidly
1. Check for data bloat
2. Run VACUUM ANALYZE
3. Review deleted_at records (soft deletes)
4. Consider data archival strategy

### Storage Quota Exceeded
1. Review uploaded file sizes
2. Run cleanup script for deleted scans
3. Compress existing images
4. Upgrade storage tier

### Connection Failures
1. Check Supabase status page
2. Verify SSL certificate
3. Check firewall rules
4. Review connection string
5. Contact Supabase support

---

## Metrics Reference

### Key Performance Indicators (KPIs)

#### Database Performance
- **Query Response Time**: <100ms (p95)
- **Connection Count**: <80% capacity
- **Cache Hit Ratio**: >95%
- **Index Usage**: >90% of queries

#### Storage Performance
- **Upload Success Rate**: >99%
- **Average File Size**: 2-5 MB
- **Storage Growth**: <10 GB/month
- **Bandwidth Usage**: <150 GB/month

#### System Health
- **Uptime**: >99.9%
- **Error Rate**: <0.1%
- **Backup Success Rate**: 100%
- **RTO**: <30 minutes
- **RPO**: <24 hours

---

## Troubleshooting

### High CPU Usage
```sql
-- Find queries consuming CPU
SELECT 
    pid,
    usename,
    query,
    state,
    query_start
FROM pg_stat_activity
WHERE state = 'active'
ORDER BY query_start;

-- Kill problematic query
SELECT pg_terminate_backend(pid);
```

### High Memory Usage
```sql
-- Check memory settings
SHOW shared_buffers;
SHOW effective_cache_size;
SHOW work_mem;
```

### Connection Pool Exhaustion
```sql
-- View all connections
SELECT * FROM pg_stat_activity;

-- Kill idle connections
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle'
  AND query_start < NOW() - INTERVAL '1 hour';
```

---

## Best Practices

### DO ✅
- Monitor continuously in production
- Set up alerts for critical thresholds
- Review slow query log weekly
- Track storage growth trends
- Keep monitoring scripts updated
- Document alert responses
- Test alert system regularly

### DON'T ❌
- Ignore slow query warnings
- Set alert thresholds too high
- Monitor without taking action
- Skip daily health checks
- Forget to rotate logs
- Disable monitoring to "save resources"
- Ignore connection count warnings

---

## Resources

### Supabase Documentation
- [Database Monitoring](https://supabase.com/docs/guides/database/monitoring)
- [Performance Tuning](https://supabase.com/docs/guides/database/performance)
- [Extensions](https://supabase.com/docs/guides/database/extensions)

### PostgreSQL Documentation
- [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html)
- [Monitoring](https://www.postgresql.org/docs/current/monitoring.html)
- [System Views](https://www.postgresql.org/docs/current/views-overview.html)

### Tools
- pgAdmin: GUI for PostgreSQL
- pgBadger: Log analyzer
- PgHero: Performance dashboard
- Grafana: Metrics visualization
