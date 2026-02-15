# Backend Maintenance Scripts

This directory contains maintenance scripts and documentation for the NutriPlot AI backend.

## Overview

The maintenance system provides automated tools for monitoring, analyzing, and maintaining the backend application in production.

## Scripts

### 1. Monitoring Dashboard (`dashboard.py`)
Real-time system health monitoring with comprehensive metrics.

**Usage:**
```bash
python dashboard.py
python dashboard.py --url http://production-url.com
```

**Monitors:**
- API health status
- Cache performance (hit rate, size)
- Database connection pool usage
- Performance metrics (response times, error rates)
- Missing database indexes

**Output:**
- ASCII dashboard with color-coded status
- Actionable recommendations
- Exit codes: 0 (OK), 1 (Warning), 2 (Critical)

**Run:** Daily or on-demand

---

### 2. Error Monitor (`monitor_errors.py`)
Analyzes application logs to identify error patterns.

**Usage:**
```bash
python monitor_errors.py                    # Last 24 hours
python monitor_errors.py --hours 168        # Last week
python monitor_errors.py --log-dir ../logs  # Custom log directory
```

**Analyzes:**
- Error types and frequency
- Errors by endpoint
- Errors by user
- Warning patterns

**Output:**
- Detailed error report in `reports/`
- Error categorization (validation, auth, database, ML, etc.)
- Severity assessment
- Recommendations

**Run:** Daily

---

### 3. Slow Query Reviewer (`review_slow_queries.py`)
Database performance analysis and optimization recommendations.

**Usage:**
```bash
python review_slow_queries.py
```

**Checks:**
- Missing database indexes
- Index usage statistics
- Table statistics (size, row count)
- Common query performance (with EXPLAIN ANALYZE)

**Output:**
- Query performance report in `reports/`
- SQL to create missing indexes
- Optimization recommendations
- Table maintenance suggestions (VACUUM, REINDEX)

**Run:** Weekly

---

### 4. Dependency Updater (`update_dependencies.py`)
Checks for outdated packages and security vulnerabilities.

**Usage:**
```bash
python update_dependencies.py
```

**Checks:**
- Outdated packages (via `pip list --outdated`)
- Security vulnerabilities (via `pip-audit`)
- Creates requirements.txt backup

**Output:**
- Update report in `reports/`
- List of outdated packages with versions
- Security vulnerabilities with CVE IDs
- Update commands to run

**Run:** Monthly or after security advisories

---

## Documentation

### MAINTENANCE_PLAYBOOK.md
Comprehensive guide for ongoing maintenance tasks.

**Contains:**
- Daily maintenance checklist
- Weekly maintenance procedures
- Monthly maintenance tasks
- Incident response procedures
- Troubleshooting guide
- Emergency contacts

### DOCUMENTATION_UPDATE_GUIDE.md
Guidelines for keeping documentation up-to-date.

**Contains:**
- When to update documentation
- Documentation standards
- Review checklists
- Templates for new documentation
- Version control best practices

---

## Directory Structure

```
maintenance/
├── dashboard.py                    # Monitoring dashboard script
├── monitor_errors.py              # Error log analyzer
├── review_slow_queries.py         # Database performance checker
├── update_dependencies.py         # Dependency update checker
├── MAINTENANCE_PLAYBOOK.md        # Maintenance procedures guide
├── DOCUMENTATION_UPDATE_GUIDE.md  # Documentation guidelines
├── README.md                      # This file
└── reports/                       # Generated reports directory
    ├── error_report_*.txt
    ├── slow_query_report_*.txt
    └── update_report_*.txt
```

---

## Quick Start

### First Time Setup

1. **Install dependencies** (if not already installed):
   ```bash
   pip install pip-audit requests
   ```

2. **Test the dashboard**:
   ```bash
   # Make sure API is running first
   cd backend
   uvicorn main:app --reload

   # In another terminal
   cd backend/maintenance
   python dashboard.py
   ```

3. **Run initial checks**:
   ```bash
   # Check for errors
   python monitor_errors.py

   # Check database performance
   python review_slow_queries.py

   # Check dependencies
   python update_dependencies.py
   ```

### Daily Workflow

```bash
# Morning: Check system health
python dashboard.py

# If issues detected, investigate:
python monitor_errors.py --hours 24
```

### Weekly Workflow

```bash
# Friday afternoon: Database review
python review_slow_queries.py

# Review the report and apply recommendations
```

### Monthly Workflow

```bash
# First of month: Check for updates
python update_dependencies.py

# Review report and schedule updates
```

---

## Integration with Monitoring Services

### Sentry Integration
The error monitor complements Sentry by:
- Aggregating local log data
- Providing regex-based error categorization
- Identifying endpoint-specific issues
- Tracking error trends over time

**Access Sentry:**
```bash
# Dashboard URL (configure in .env)
SENTRY_DSN=https://your-sentry-dsn
```

### Database Monitoring
For production PostgreSQL databases:

```sql
-- Enable pg_stat_statements extension
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- View slow queries
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
```

---

## Exit Codes

All scripts return meaningful exit codes:

- `0`: Success, no issues
- `1`: Warning, issues detected but not critical
- `2`: Critical, immediate action required

**Use in automation:**
```bash
# Run dashboard and alert if critical
python dashboard.py
if [ $? -eq 2 ]; then
    echo "Critical issues detected!" | mail -s "Alert" admin@example.com
fi
```

---

## Automation

### Cron Jobs (Linux/macOS)

```bash
# Edit crontab
crontab -e

# Daily dashboard at 9 AM
0 9 * * * cd /path/to/backend/maintenance && python dashboard.py >> /var/log/nutriplot/dashboard.log 2>&1

# Daily error monitoring at 6 PM
0 18 * * * cd /path/to/backend/maintenance && python monitor_errors.py >> /var/log/nutriplot/errors.log 2>&1

# Weekly slow query review (Fridays at 5 PM)
0 17 * * 5 cd /path/to/backend/maintenance && python review_slow_queries.py >> /var/log/nutriplot/queries.log 2>&1

# Monthly dependency check (1st of month at 10 AM)
0 10 1 * * cd /path/to/backend/maintenance && python update_dependencies.py >> /var/log/nutriplot/updates.log 2>&1
```

### Windows Task Scheduler

```powershell
# Daily dashboard at 9 AM
schtasks /create /tn "NutriPlot Dashboard" /tr "python C:\path\to\backend\maintenance\dashboard.py" /sc daily /st 09:00

# Daily error monitoring at 6 PM
schtasks /create /tn "NutriPlot Error Monitor" /tr "python C:\path\to\backend\maintenance\monitor_errors.py" /sc daily /st 18:00
```

### Docker Compose (separate service)

```yaml
# In docker-compose.yml
services:
  maintenance:
    build: .
    command: python maintenance/dashboard.py
    environment:
      - API_URL=http://api:8000
    depends_on:
      - api
      - db
    # Run on-demand or with cron in container
```

---

## Troubleshooting

### Script Import Errors

**Problem:** `ModuleNotFoundError: No module named 'utils'`

**Solution:**
```bash
# Make sure to run from maintenance/ directory
cd backend/maintenance
python dashboard.py

# Or set PYTHONPATH
export PYTHONPATH=/path/to/backend
python maintenance/dashboard.py
```

### Database Connection Fails

**Problem:** `Could not connect to database`

**Solution:**
```bash
# Check DATABASE_URL in .env
cat ../.env | grep DATABASE_URL

# Test connection
python -c "from utils.database import engine; print(engine.connect())"
```

### API Unreachable

**Problem:** Dashboard shows "API unreachable"

**Solution:**
```bash
# Check if API is running
curl http://localhost:8000/api/v1/health

# Start API
cd backend
uvicorn main:app --reload
```

### No Logs to Analyze

**Problem:** `No log files found`

**Solution:**
```bash
# Create logs directory if needed
mkdir -p ../logs

# Run API to generate logs
uvicorn main:app --reload

# Check logging configuration
python -c "from config import settings; print(settings.LOG_FILE)"
```

---

## Best Practices

1. **Run dashboard daily** - Quick health check (2 minutes)
2. **Review errors weekly** - Identify patterns early
3. **Check database monthly** - Prevent performance degradation
4. **Update dependencies quarterly** - Balance stability and security
5. **Keep reports** - Track trends over time
6. **Automate where possible** - Consistency is key
7. **Act on recommendations** - Don't just collect reports

---

## Support

For issues with maintenance scripts:

1. Check the [MAINTENANCE_PLAYBOOK.md](MAINTENANCE_PLAYBOOK.md)
2. Review [TROUBLESHOOTING.md](../TROUBLESHOOTING.md)
3. Check recent commits for changes
4. Search existing issues in repository

---

## Contributing

When adding new maintenance scripts:

1. Follow the naming convention: `action_subject.py`
2. Include comprehensive docstrings
3. Add to this README
4. Update MAINTENANCE_PLAYBOOK.md
5. Test with various inputs
6. Document exit codes
7. Generate reports in `reports/` directory
8. Use consistent logging format

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-02-12 | Initial maintenance system |

---

## License

Same as main project.
