# NutriPlot AI Backend - Maintenance Playbook

## Table of Contents
1. [Daily Maintenance](#daily-maintenance)
2. [Weekly Maintenance](#weekly-maintenance)
3. [Monthly Maintenance](#monthly-maintenance)
4. [On-Demand Tasks](#on-demand-tasks)
5. [Incident Response](#incident-response)
6. [Scripts Reference](#scripts-reference)
7. [Troubleshooting Guide](#troubleshooting-guide)

---

## Daily Maintenance

### 1. Monitor System Health (5 minutes)
Run the monitoring dashboard to check system status:

```bash
cd backend/maintenance
python dashboard.py
```

**What to check:**
- ✅ API status is "healthy"
- ✅ Database connection is working
- ✅ Cache hit rate > 60%
- ✅ Database pool usage < 70%
- ✅ Average response time < 500ms
- ✅ Error rate < 1%

**If issues detected:**
- API unreachable → Check if server is running: `uvicorn main:app --reload`
- High error rate → Run error monitoring: `python monitor_errors.py`
- Slow responses → Check slow queries: `python review_slow_queries.py`

### 2. Review Error Logs (10 minutes)
Check for errors in the last 24 hours:

```bash
python monitor_errors.py --hours 24
```

**Review the report:**
- Check error types and frequency
- Identify patterns (same endpoint failing repeatedly)
- Check if specific users experiencing issues
- Review stack traces in Sentry dashboard

**Action items:**
- **Critical errors (>50/day):** Investigate immediately
- **Validation errors (>100/day):** Check API documentation or client code
- **Database errors (>10/day):** Check database connectivity and queries
- **ML errors (>5/day):** Verify model file and input validation

---

## Weekly Maintenance

### 1. Database Performance Review (15 minutes)
Run slow query analysis:

```bash
python review_slow_queries.py
```

**Review the report:**
- Check for missing indexes → Create them immediately (HIGH priority)
- Identify slow queries (>1000ms) → Optimize with EXPLAIN ANALYZE
- Review table sizes → Plan for data archival if needed
- Check index usage → Remove unused indexes to reduce write overhead

**Common optimizations:**
```sql
-- Create missing spatial index
CREATE INDEX idx_fields_location ON fields USING GIST (boundary);

-- Create missing foreign key index
CREATE INDEX idx_scans_field_id ON scans (field_id);

-- Vacuum large tables
VACUUM ANALYZE scans;
VACUUM ANALYZE fields;
```

### 2. Cache Performance Analysis (5 minutes)
Check cache statistics:

```bash
curl http://localhost:8000/api/v1/performance/cache-stats
```

**Evaluate cache effectiveness:**
- **Hit rate < 60%:** Increase TTL values in `.env`
- **Cache size = 0:** Verify `ENABLE_CACHING=True` in `.env`
- **High miss rate on specific endpoints:** Add caching decorators

**Adjust cache settings:**
```bash
# In .env
CACHE_DEFAULT_TTL=600  # Increase from 300 to 600 seconds
CACHE_GEOJSON_TTL=1800  # Increase for stable GeoJSON data
```

### 3. Log File Rotation (5 minutes)
Check log file sizes and rotate if needed:

```bash
# Check log sizes (Windows)
Get-ChildItem ..\logs\*.log | Select-Object Name, @{Name="SizeMB";Expression={[math]::Round($_.Length/1MB, 2)}}

# If logs > 100MB, archive them
$date = Get-Date -Format "yyyyMMdd"
Compress-Archive -Path ..\logs\*.log -DestinationPath ..\logs\archive\logs_$date.zip
Remove-Item ..\logs\*.log
```

---

## Monthly Maintenance

### 1. Dependency Updates (30 minutes)
Check for outdated packages and security vulnerabilities:

```bash
python update_dependencies.py
```

**Review the report:**
- **PRIORITY: Security vulnerabilities** → Update immediately
- **Regular updates** → Review CHANGELOG, test in dev, deploy

**Update process:**
1. Backup current requirements: `cp requirements.txt requirements.backup.txt`
2. Update specific package: `pip install --upgrade package-name`
3. Test locally: `pytest`
4. Update requirements: `pip freeze > requirements.txt`
5. Commit and deploy to staging
6. Monitor errors after deployment

**Critical packages to keep updated:**
- `fastapi` - Security and performance improvements
- `sqlalchemy` - Database security and features
- `pydantic` - Validation improvements
- `uvicorn` - Server security and performance
- `tensorflow` - ML model compatibility
- `supabase` - Storage and auth security

### 2. Database Maintenance (20 minutes)
Perform database optimization:

```sql
-- Vacuum all tables
VACUUM ANALYZE users;
VACUUM ANALYZE fields;
VACUUM ANALYZE scans;
VACUUM ANALYZE nutritional_issues;
VACUUM ANALYZE prescriptions;

-- Reindex if needed
REINDEX TABLE scans;
REINDEX TABLE fields;

-- Check for database bloat
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) AS external_size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### 3. Storage Cleanup (15 minutes)
Review and clean up old storage files:

**Scan storage:**
- Delete scans older than 1 year (if retention policy allows)
- Remove orphaned images (scans deleted but images remain)
- Archive historical data to cold storage

**Log storage:**
- Archive logs older than 90 days
- Delete archived logs older than 1 year

### 4. Documentation Updates (20 minutes)
Review and update documentation:

```bash
# See documentation update guide
cat README.md  # Update if API changed
cat PHASE_*_GUIDE.md  # Update guides if features changed
```

**Check for:**
- New API endpoints added → Update API_EXAMPLES.md
- New environment variables → Update ENVIRONMENT_VARIABLES.md
- Configuration changes → Update .env.example
- New features → Update README.md
- Bug fixes → Update TROUBLESHOOTING.md

---

## On-Demand Tasks

### When Performance Degrades

**Symptom:** Response times > 1000ms

**Investigation:**
```bash
# 1. Check current metrics
python dashboard.py

# 2. Review slow queries
python review_slow_queries.py

# 3. Check error logs
python monitor_errors.py --hours 24

# 4. Check database pool
curl http://localhost:8000/api/v1/performance/database-stats
```

**Common causes:**
- Missing indexes → Create them
- High database pool usage → Increase `DB_POOL_SIZE`
- Cache disabled or low hit rate → Enable/tune caching
- Network latency to Supabase → Check network connectivity

### When Error Rate Spikes

**Symptom:** Error rate > 5%

**Investigation:**
```bash
# Run error monitoring with shorter lookback
python monitor_errors.py --hours 6

# Check Sentry dashboard for stack traces
# https://sentry.io/organizations/your-org/issues/
```

**Common causes:**
- **Database errors:** Connection pool exhausted or database down
- **Storage errors:** Supabase credentials expired or bucket permissions changed
- **ML errors:** Model file missing or corrupted
- **Validation errors:** API client sending malformed requests

### When Deployment Fails

**Rolling back:**
```bash
# Git rollback
git revert HEAD
git push origin main

# Docker rollback (if using containers)
docker-compose down
git checkout previous-tag
docker-compose up -d
```

**Verifying deployment:**
```bash
# Check health endpoint
curl http://your-domain.com/api/v1/health

# Check metrics
curl http://your-domain.com/api/v1/metrics

# Run monitoring dashboard
python dashboard.py --url http://your-domain.com
```

---

## Incident Response

### Critical Incidents (API Down)

**Severity:** P0 - Immediate action required

**Response steps:**
1. **Check if API is running:**
   ```bash
   curl http://localhost:8000/api/v1/health
   ```

2. **Check logs for errors:**
   ```bash
   cat ../logs/nutriplot.log | tail -100
   ```

3. **Restart API server:**
   ```bash
   # Development
   uvicorn main:app --reload

   # Production (systemd)
   sudo systemctl restart nutriplot-api

   # Production (Docker)
   docker-compose restart api
   ```

4. **Verify recovery:**
   ```bash
   python dashboard.py
   ```

5. **Post-mortem:**
   - Review error logs
   - Identify root cause
   - Document incident
   - Implement prevention measures

### High Error Rate

**Severity:** P1 - Address within 1 hour

**Response steps:**
1. **Run error monitoring:**
   ```bash
   python monitor_errors.py --hours 1
   ```

2. **Identify error pattern:**
   - Same endpoint? → Check that endpoint's code
   - Same user? → Check for abuse or client issue
   - Same error type? → Check infrastructure (DB, storage, etc.)

3. **Implement fix:**
   - Code bug → Deploy fix
   - Infrastructure issue → Restart/scale service
   - Abuse pattern → Temporarily block user/IP

4. **Monitor recovery:**
   ```bash
   python dashboard.py
   ```

### Slow Performance

**Severity:** P2 - Address within 4 hours

**Response steps:**
1. **Check metrics:**
   ```bash
   python dashboard.py
   curl http://localhost:8000/api/v1/metrics
   ```

2. **Review slow queries:**
   ```bash
   python review_slow_queries.py
   ```

3. **Check resource usage:**
   ```bash
   # CPU and memory
   Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Select-Object ProcessName, CPU, WorkingSet

   # Database connections
   curl http://localhost:8000/api/v1/performance/database-stats
   ```

4. **Immediate mitigations:**
   - Increase cache TTL
   - Increase database pool size
   - Add missing indexes
   - Enable compression if disabled

### Security Incident

**Severity:** P0 - Immediate action required

**Response steps:**
1. **Identify attack vector:**
   - Check error logs for suspicious patterns
   - Review rate limiter logs
   - Check authentication failures

2. **Immediate mitigation:**
   ```bash
   # If specific IP attacking
   # Block at firewall/load balancer level
   
   # If credentials compromised
   # Rotate JWT secret
   # Invalidate all tokens
   # Force password reset
   ```

3. **Investigate:**
   - Review Sentry breadcrumbs
   - Check database for unauthorized access
   - Review storage access logs
   - Check for data exfiltration

4. **Harden security:**
   - Update authentication logic
   - Strengthen rate limits
   - Add additional validation
   - Enable additional monitoring

---

## Scripts Reference

### Monitoring Scripts

| Script | Purpose | Frequency | Command |
|--------|---------|-----------|---------|
| `dashboard.py` | System health overview | Daily | `python dashboard.py` |
| `monitor_errors.py` | Error log analysis | Daily | `python monitor_errors.py` |
| `review_slow_queries.py` | Database performance | Weekly | `python review_slow_queries.py` |
| `update_dependencies.py` | Package updates | Monthly | `python update_dependencies.py` |

### Script Options

**dashboard.py:**
```bash
python dashboard.py --url http://localhost:8000  # Custom API URL
```

**monitor_errors.py:**
```bash
python monitor_errors.py --hours 24     # Last 24 hours (default)
python monitor_errors.py --hours 168    # Last week
python monitor_errors.py --log-dir ../logs  # Custom log directory
```

**review_slow_queries.py:**
```bash
python review_slow_queries.py  # Uses default threshold (1000ms)
```

**update_dependencies.py:**
```bash
python update_dependencies.py  # Check all dependencies
```

---

## Troubleshooting Guide

### Common Issues

#### 1. API Won't Start

**Symptoms:**
```
uvicorn main:app --reload
Error: ... cannot import ... or port already in use
```

**Solutions:**
```bash
# Check if port is in use
netstat -ano | findstr :8000

# Kill process using port (Windows)
taskkill /PID <PID> /F

# Check for import errors
python -c "import main"

# Verify environment
python -c "from config import settings; print(settings.DATABASE_URL)"
```

#### 2. Database Connection Fails

**Symptoms:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solutions:**
```bash
# Check database URL in .env
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Test connection manually
python -c "from utils.database import engine; print(engine.connect())"

# Verify PostGIS extension
# psql: SELECT PostGIS_version();
```

#### 3. High Memory Usage

**Symptoms:** Python process using > 2GB RAM

**Solutions:**
```bash
# Check database pool size
# Reduce in .env:
DB_POOL_SIZE=10  # Down from 20
DB_MAX_OVERFLOW=5  # Down from 10

# Check cache size
curl http://localhost:8000/api/v1/performance/cache-stats

# Clear cache
# In Python:
from utils.caching import cache
cache.clear()
```

#### 4. Slow Queries

**Symptoms:** Response times > 2000ms

**Solutions:**
```bash
# Run query analysis
python review_slow_queries.py

# Check for missing indexes (common cause)
# Create spatial indexes
CREATE INDEX idx_fields_boundary ON fields USING GIST (boundary);
CREATE INDEX idx_scans_location ON scans USING GIST (location);

# Create regular indexes
CREATE INDEX idx_scans_field_id ON scans (field_id);
CREATE INDEX idx_scans_user_id ON scans (user_id);
```

### Emergency Contacts

**For production issues:**
- Database admin: [Contact info]
- DevOps team: [Contact info]
- Security team: [Contact info]

**External services:**
- Supabase status: https://status.supabase.com/
- Sentry status: https://status.sentry.io/

---

## Maintenance Schedule Template

Copy this to track your maintenance tasks:

```markdown
# Week of [Date]

## Daily Checks
- [ ] Monday: Dashboard check
- [ ] Tuesday: Dashboard check
- [ ] Wednesday: Dashboard check + Error monitoring
- [ ] Thursday: Dashboard check
- [ ] Friday: Dashboard check

## Weekly Tasks (Friday)
- [ ] Database performance review
- [ ] Cache performance analysis
- [ ] Log file check

## Monthly Tasks (1st of month)
- [ ] Dependency updates
- [ ] Database maintenance (VACUUM, REINDEX)
- [ ] Storage cleanup
- [ ] Documentation review

## Notes:
[Any observations or issues encountered]
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-02-12 | Initial maintenance playbook |

---

## Additional Resources

- [Backend README](../README.md)
- [Architecture Documentation](../ARCHITECTURE.md)
- [Troubleshooting Guide](../TROUBLESHOOTING.md)
- [Phase Guides](../PHASE_*_GUIDE.md)
- [Sentry Documentation](https://docs.sentry.io/)
- [PostgreSQL Performance](https://www.postgresql.org/docs/current/performance-tips.html)
