# Phase 16: Logging and Monitoring - Implementation Guide

**Comprehensive Logging and Monitoring Infrastructure**

---

## Overview

Phase 16 implements **production-ready logging and monitoring** for the NutriPlot AI backend API. This includes structured logging, request tracing, performance monitoring, and error tracking with Sentry integration.

### What Was Accomplished

**Phase 16.1: Logging Setup ✅**
- Structured JSON logging for log aggregation
- Colored console logging for development
- Request correlation with unique IDs
- Slow request/query detection
- File rotation for log management

**Phase 16.2: Monitoring Integration ✅**
- Sentry error tracking
- Performance monitoring with metrics endpoint
- Request/response timing
- Database query performance tracking
- User context in error reports

---

## Phase 16.1: Logging Setup

### Files Created

#### 1. `utils/logger.py` - Core Logging Module

**Features:**
- **JSON Formatter**: Structured logs for production
- **Text Formatter**: Colored output for development
- **Logger Factory**: Get configured logger instances
- **Context Adapters**: Add request_id, user_id to logs

**Configuration (config.py):**
```python
# Logging Configuration
LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT: str = "json"  # json or text
LOG_FILE: str = "logs/nutriplot.log"
LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT: int = 5
ENABLE_REQUEST_LOGGING: bool = True
ENABLE_DB_LOGGING: bool = False
ENABLE_PERFORMANCE_LOGGING: bool = True
```

**Usage Examples:**

```python
# Basic logging
from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Processing field creation")
logger.error("Field not found", extra={"field_id": field_id})
```

```python
# Logging with context (automatic request_id, user_id)
from utils.logger import create_logger_with_context

logger = create_logger_with_context(
    __name__,
    request_id="req-123",
    user_id="user-456"
)
logger.info("Creating scan")  # Automatically includes context
```

**JSON Log Output:**
```json
{
  "timestamp": "2026-02-12T14:30:45.123456Z",
  "level": "INFO",
  "logger": "services.field_service",
  "message": "Field created successfully",
  "module": "field_service",
  "function": "create_field",
  "line": 42,
  "request_id": "req-123",
  "user_id": "user-456",
  "duration_ms": 145,
  "field_id": "field-789"
}
```

**Text Log Output (Development):**
```
2026-02-12 14:30:45 | INFO     | services.field_service | Field created successfully [request_id=req-123 user_id=user-456 duration=145ms]
```

#### 2. `utils/request_logger.py` - HTTP Request Logging

**RequestLoggingMiddleware Features:**
- Generate unique request ID for each request
- Log request method, path, query params
- Log response status code and duration
- Detect slow requests (>2s configurable)
- Add X-Request-ID header to responses
- Skip logging for health/docs endpoints

**Logged Information:**
```python
# Incoming request
{
  "timestamp": "2026-02-12T14:30:45Z",
  "level": "INFO",
  "message": "POST /api/v1/fields",
  "request_id": "e4c8b2d1-...",
  "user_id": "user-123",
  "method": "POST",
  "path": "/api/v1/fields",
  "query_params": {},
  "client_host": "192.168.1.100",
  "user_agent": "Mozilla/5.0 ..."
}

# Response
{
  "timestamp": "2026-02-12T14:30:45.234Z",
  "level": "INFO",
  "message": "POST /api/v1/fields - 201",
  "request_id": "e4c8b2d1-...",
  "user_id": "user-123",
  "status_code": 201,
  "duration_ms": 234
}

# Slow request warning
{
  "level": "WARNING",
  "message": "Slow request detected: 3245ms",
  "duration_ms": 3245,
  "threshold_ms": 2000
}
```

**PerformanceMonitoringMiddleware:**
- Track total requests
- Track error count and rate
- Calculate average response time
- Add X-Response-Time header

**Access metrics:**
```bash
GET /api/v1/metrics
```

**Response:**
```json
{
  "total_requests": 1523,
  "total_errors": 12,
  "error_rate_percent": 0.79,
  "avg_response_time_ms": 145
}
```

#### 3. `utils/db_logger.py` - Database Query Logging

**setup_db_logging():**
- Listens to SQLAlchemy query events
- Logs query execution time
- Detects slow queries (>1s configurable)

**Slow Query Log:**
```json
{
  "level": "WARNING",
  "message": "Slow query detected: 1523ms",
  "query": "SELECT * FROM scans WHERE field_id = ...",
  "duration_ms": 1523,
  "threshold_ms": 1000
}
```

**log_db_operation Decorator:**
```python
from utils.db_logger import log_db_operation

@log_db_operation("create_field")
async def create_field(db, data):
    # Database operations
    return field

# Logs:
# "Starting DB operation: create_field"
# "DB operation completed: create_field" (with duration)
# Or "DB operation failed: create_field" (with error)
```

### Configuration

**.env File:**
```env
# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json  # or text for development
LOG_FILE=logs/nutriplot.log
ENABLE_REQUEST_LOGGING=True
ENABLE_DB_LOGGING=False  # Set True to debug queries
ENABLE_PERFORMANCE_LOGGING=True

# Thresholds
SLOW_QUERY_THRESHOLD=1.0  # seconds
SLOW_REQUEST_THRESHOLD=2.0  # seconds
```

**Log Levels:**
- **DEBUG**: Verbose, all operations (dev only)
- **INFO**: General operation logs (default)
- **WARNING**: Slow queries/requests, deprecations
- **ERROR**: Application errors
- **CRITICAL**: System failures

### Log Files

**Location:** `backend/logs/nutriplot.log`

**Rotation:**
- Max size: 10MB per file
- Backup count: 5 files
- Total max logs: ~50MB

**File naming:**
- `nutriplot.log` - Current log
- `nutriplot.log.1` - Previous log  
- `nutriplot.log.2` - Older log
- etc...

### Viewing Logs

**Tail logs in real-time:**
```powershell
# Windows
Get-Content logs/nutriplot.log -Wait -Tail 50

# Linux/Mac
tail -f logs/nutriplot.log
```

**Parse JSON logs:**
```powershell
# Filter by level
Get-Content logs/nutriplot.log | ConvertFrom-Json | Where-Object {$_.level -eq "ERROR"}

# Filter by user
Get-Content logs/nutriplot.log | ConvertFrom-Json | Where-Object {$_.user_id -eq "user-123"}
```

**Using jq (Linux/Mac):**
```bash
# Filter errors
cat logs/nutriplot.log | jq 'select(.level == "ERROR")'

# Get slow requests
cat logs/nutriplot.log | jq 'select(.duration_ms > 2000)'
```

---

## Phase 16.2: Monitoring Integration

### Sentry Setup

#### 1. `utils/sentry_integration.py` - Sentry Module

**Features:**
- Error tracking
- Performance monitoring (APM)
- User context
- Breadcrumb tracking
- Error filtering

**Configuration:**
```env
# Sentry
SENTRY_DSN=https://xxx@xxx.ingest.sentry.io/xxx
SENTRY_ENVIRONMENT=production  # development, staging, production
SENTRY_TRACES_SAMPLE_RATE=0.1  # 10% of transactions for performance
ENABLE_SENTRY=True
```

**Get Sentry DSN:**
1. Create account at https://sentry.io
2. Create new project → FastAPI
3. Copy DSN from project settings
4. Add to `.env` file

**Initialization:**
```python
# main.py (done automatically on startup)
from utils.sentry_integration import init_sentry

init_sentry()  # Initializes if ENABLE_SENTRY=True and DSN set
```

#### 2. Sentry Usage

**Automatic Error Capture:**
```python
# Any unhandled exception is automatically sent to Sentry
@router.get("/fields/{field_id}")
async def get_field(field_id: str):
    field = db.query(Field).filter(Field.id == field_id).first()
    
    if not field:
        raise HTTPException(404, "Field not found")  # Won't be sent (404)
    
    return process_field(field)  # Any error here → Sentry
```

**Manual Error Capture:**
```python
from utils.sentry_integration import capture_exception

try:
    result = risky_operation()
except Exception as e:
    capture_exception(
        e,
        user_id="user-123",
        operation="process_scan",
        field_id="field-456"
    )
    raise
```

**Capture Messages:**
```python
from utils.sentry_integration import capture_message

# Log important events
capture_message(
    "ML model confidence below threshold",
    level="warning",
    confidence=0.42,
    model_version="1.0.0"
)
```

**Set User Context:**
```python
from utils.sentry_integration import set_user_context

# After authentication
set_user_context(user_id="user-123", email="user@example.com")

# All subsequent errors will include user info
```

**Add Breadcrumbs:**
```python
from utils.sentry_integration import add_breadcrumb

# Track user actions
add_breadcrumb("User logged in", category="auth", user_id="user-123")
add_breadcrumb("Field created", category="database", field_id="field-456")
add_breadcrumb("Scan uploaded", category="storage", file_size_mb=2.3)

# If error occurs, Sentry shows breadcrumb trail
```

#### 3. Sentry Dashboard

**Access:** https://sentry.io → Your Project

**Features:**
- **Issues**: Grouped errors with stack traces
- **Performance**: Transaction timing, slow endpoints
- **Releases**: Track errors by version
- **Alerts**: Email/Slack notifications
- **User Feedback**: Capture user reports

**Example Issue:**
```
HTTPException: Field not found
  File "routes/field.py", line 42, in get_field
  File "services/field_service.py", line 18, in get_field_by_id

User: user@example.com (user-123)
Request ID: e4c8b2d1-...
Environment: production
Release: nutriplot-backend@1.0.0

Breadcrumbs:
  1. User logged in (auth) - 2s ago
  2. GET /api/v1/fields (http) - 1s ago
  3. Query fields table (database) - 0.5s ago
```

### Performance Monitoring

**Metrics Endpoint:**
```bash
GET /api/v1/metrics
```

**Response:**
```json
{
  "total_requests": 1523,
  "total_errors": 12,
  "error_rate_percent": 0.79,
  "avg_response_time_ms": 145
}
```

**Use Cases:**
- Grafana dashboards
- Prometheus integration
- Custom monitoring tools
- Performance alerts

**Response Headers:**
```
X-Request-ID: e4c8b2d1-...  # For tracing logs
X-Response-Time: 145ms       # Performance tracking
```

---

## Testing

### Test Logging

```python
# test_logging.py
def test_logger_creates_logs():
    from utils.logger import get_logger
    
    logger = get_logger(__name__)
    logger.info("Test message", extra={"test": True})
    
    # Check logs/nutriplot.log for entry
    with open("logs/nutriplot.log") as f:
        logs = f.readlines()
        assert "Test message" in logs[-1]
```

### Test Request Logging

```bash
# Start server
python main.py

# Make request
curl http://localhost:8000/api/v1/health

# Check logs
Get-Content logs/nutriplot.log -Tail 10

# Should see:
# {"message": "GET /api/v1/health", "request_id": "...", ...}
# {"message": "GET /api/v1/health - 200", "duration_ms": 15, ...}
```

### Test Sentry (if configured)

```python
# test_sentry.py
from utils.sentry_integration import capture_message

capture_message("Test Sentry integration", level="info")

# Check Sentry dashboard for message
```

---

## Production Deployment

### 1. Update Environment Variables

```env
# Production logging
LOG_LEVEL=WARNING  # Less verbose
LOG_FORMAT=json    # Machine-readable
ENABLE_REQUEST_LOGGING=True
ENABLE_DB_LOGGING=False  # Only for debugging
ENABLE_PERFORMANCE_LOGGING=True

# Production Sentry
SENTRY_DSN=https://your-real-dsn@sentry.io/xxx
SENTRY_ENVIRONMENT=production
SENTRY_TRACES_SAMPLE_RATE=0.1  # 10% sampling for performance
ENABLE_SENTRY=True
```

### 2. Log Aggregation

**Option 1: CloudWatch (AWS)**
```bash
# Install AWS CLI
pip install awscli

# Stream logs to CloudWatch
aws logs put-log-events --log-group-name /nutriplot/api --log-stream-name backend
```

**Option 2: Datadog**
```bash
# Install Datadog agent
# Configure log collection from logs/nutriplot.log
```

**Option 3: Elasticsearch + Kibana (ELK Stack)**
```yaml
# filebeat.yml
filebeat.inputs:
  - type: log
    paths:
      - /app/logs/nutriplot.log
    json.keys_under_root: true
    
output.elasticsearch:
  hosts: ["elasticsearch:9200"]
```

### 3. Monitoring Alerts

**Sentry Alerts:**
- High error rate (>5% of requests)
- Slow transactions (>2s)
- New error types

**Grafana Dashboards:**
- Request throughput (/api/v1/metrics)
- Error rate over time
- Average response time
- Endpoint-specific metrics

---

## Troubleshooting

### Issue: Logs Not Creating

**Solution:**
```powershell
# Create logs directory
New-Item -ItemType Directory -Path logs

# Check permissions
icacls logs

# Verify LOG_FILE path in config.py
```

### Issue: Sentry Not Tracking Errors

**Check:**
1. `ENABLE_SENTRY=True` in .env
2. `SENTRY_DSN` is correct
3. Check startup logs for "Sentry initialized"
4. Test with manual capture:
   ```python
   from utils.sentry_integration import capture_message
   capture_message("Test", level="info")
   ```

### Issue: Too Many Logs

**Solution:**
```env
# Reduce verbosity
LOG_LEVEL=WARNING

# Disable request logging
ENABLE_REQUEST_LOGGING=False

# Disable DB logging
ENABLE_DB_LOGGING=False
```

### Issue: Performance Impact

**Optimization:**
```env
# Use JSON format (faster than text)
LOG_FORMAT=json

# Reduce Sentry sampling
SENTRY_TRACES_SAMPLE_RATE=0.01  # 1% instead of 10%

# Disable performance logging if not needed
ENABLE_PERFORMANCE_LOGGING=False
```

---

## Best Practices

### 1. Log Levels

```python
logger.debug("Detailed diagnostic info")  # Dev only
logger.info("Normal operation")           # Default
logger.warning("Unexpected but handled")  # Monitor these
logger.error("Error occurred")            # Alerts
logger.critical("System failure")         # Immediate action
```

### 2. Structured Logging

```python
# ❌ Bad: String formatting
logger.info(f"User {user_id} created field {field_id}")

# ✅ Good: Structured data
logger.info("Field created", extra={
    "user_id": user_id,
    "field_id": field_id,
    "crop_type": "wheat"
})
```

### 3. Sensitive Data

```python
# ❌ Never log passwords, tokens, PII
logger.info(f"User password: {password}")  # NEVER!

# ✅ Redact sensitive data
logger.info("Auth successful", extra={
    "user_id": user.id,
    "email": mask_email(user.email)  # user@example.com → u***@e***.com
})
```

### 4. Error Context

```python
try:
    process_scan(scan_id)
except Exception as e:
    logger.error(
        "Scan processing failed",
        extra={
            "scan_id": scan_id,
            "error": str(e),
            "error_type": type(e).__name__
        },
        exc_info=True  # Include stack trace
    )
    raise
```

---

## Key Takeaways

**What Was Accomplished:**
- ✅ Structured JSON logging for production
- ✅ Colored console logging for development
- ✅ Request correlation with unique IDs
- ✅ Slow request/query detection
- ✅ File rotation for log management
- ✅ Sentry error tracking
- ✅ Performance monitoring (/api/v1/metrics)
- ✅ Database query performance tracking

**Benefits:**
- **Debugging**: Trace requests across logs with request_id
- **Performance**: Identify slow queries and endpoints
- **Monitoring**: Track error rates and response times
- **Alerting**: Get notified of errors via Sentry
- **Compliance**: Structured logs for audit trails

**Production Ready:**
- Log aggregation compatible (ELK, Datadog, CloudWatch)
- Error tracking with Sentry
- Performance metrics endpoint
- Configurable verbosity
- Automatic log rotation

---

**Last Updated:** February 12, 2026  
**Phase 16 Completed:** February 12, 2026  
**Implemented by:** Person 1 (Backend API Engineer)
