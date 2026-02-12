# Phase 17: Deployment Preparation - Complete Guide

**Production Configuration, Database Migrations, and Deployment Scripts**

---

## Overview

Phase 17 prepares the NutriPlot AI backend for production deployment with proper configuration management, database migration infrastructure, and deployment automation.

### What Was Accomplished

**Phase 17.1: Production Configuration ✅**
- Production environment template (.env.production)
- Enhanced development environment template
- Security best practices documentation
- Production-ready default values

**Phase 17.2: Database Migrations ✅**
- Alembic migration system initialized
- Initial migration for all database tables
- Migration documentation and commands
- Support for upgrade/downgrade operations

**Phase 17.3: Deployment Scripts ✅**
- Enhanced start.py with production mode
- Systemd service configuration (Linux)
- Supervisor configuration (cross-platform)
- Docker and Docker Compose setup
- Database initialization scripts
- Health check endpoint (already existing)
- Worker configuration and monitoring

---

## Phase 17.1: Production Configuration

### Files Created

#### 1. `.env.production` - Production Environment Template

**Purpose:** Production-ready configuration with secure defaults

**Key Features:**
- Commented security warnings
- Strong password requirements
- Minimal CORS origins
- Disabled debug mode
- Production logging levels
- Sentry integration enabled
- Performance optimizations

**Critical Settings:**

```env
# Security
DEBUG=False
JWT_SECRET_KEY=CHANGE_THIS_TO_SECURE_RANDOM_STRING_MIN_32_CHARS

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/nutriplot_prod

# CORS (production domains only)
CORS_ORIGINS=https://your-production-domain.com

# Monitoring
SENTRY_DSN=https://your-sentry-dsn@sentry.io/your-project-id
SENTRY_ENVIRONMENT=production
ENABLE_SENTRY=True

# Logging
LOG_LEVEL=WARNING
LOG_FORMAT=json

# Performance
WORKERS=4
DB_POOL_SIZE=20
```

### Deployment Checklist

**Before deploying to production:**

1. **Generate Secure JWT Secret**
   ```powershell
   # Windows PowerShell
   python -c "import secrets; print(secrets.token_urlsafe(64))"
   ```
   
   Copy output to `JWT_SECRET_KEY` in `.env.production`

2. **Configure Database URL**
   ```env
   # Example for cloud PostgreSQL
   DATABASE_URL=postgresql://nutriplot_user:STRONG_PASSWORD@db.example.com:5432/nutriplot_prod?sslmode=require
   ```

3. **Set Production Domains**
   ```env
   # Only allow your production frontend domains
   CORS_ORIGINS=https://nutriplot.com,https://www.nutriplot.com
   ```

4. **Disable Debug Mode**
   ```env
   DEBUG=False
   ```

5. **Configure Sentry**
   - Create project at https://sentry.io
   - Get DSN from project settings
   - Add to `.env.production`:
     ```env
     SENTRY_DSN=https://xxx@xxx.ingest.sentry.io/xxx
     ENABLE_SENTRY=True
     ```

6. **Set Appropriate Log Level**
   ```env
   # Production: WARNING or ERROR
   LOG_LEVEL=WARNING
   LOG_FORMAT=json
   ```

7. **Configure Workers**
   ```env
   # Recommended: 2-4x CPU cores
   WORKERS=4
   
   # Database connection pool
   DB_POOL_SIZE=20
   DB_MAX_OVERFLOW=10
   ```

### Environment Variables Reference

**Database:**
- `DATABASE_URL` - PostgreSQL connection string with credentials

**Authentication:**
- `JWT_SECRET_KEY` - Secret for JWT signing (min 32 chars)
- `JWT_ALGORITHM` - Algorithm for JWT (HS256)
- `JWT_EXPIRATION_HOURS` - Token expiration time (24)

**Supabase:**
- `SUPABASE_URL` - Supabase project URL
- `SUPABASE_KEY` - Anonymous public key
- `SUPABASE_SERVICE_KEY` - Service role key (server-side only)

**Application:**
- `DEBUG` - Enable debug mode (False in production)
- `CORS_ORIGINS` - Allowed frontend origins (comma-separated)
- `HOST` - Server host (0.0.0.0)
- `PORT` - Server port (8000)

**Logging (Phase 16):**
- `LOG_LEVEL` - DEBUG, INFO, WARNING, ERROR, CRITICAL
- `LOG_FORMAT` - json or text
- `ENABLE_REQUEST_LOGGING` - Log all HTTP requests
- `ENABLE_DB_LOGGING` - Log database queries
- `ENABLE_PERFORMANCE_LOGGING` - Track performance metrics

**Monitoring (Phase 16):**
- `SENTRY_DSN` - Sentry project DSN
- `SENTRY_ENVIRONMENT` - Environment name (development, staging, production)
- `ENABLE_SENTRY` - Enable Sentry error tracking
- `SLOW_QUERY_THRESHOLD` - Seconds before query is considered slow
- `SLOW_REQUEST_THRESHOLD` - Seconds before request is considered slow

---

## Phase 17.2: Database Migrations

### Alembic Setup

**Directory Structure:**
```
backend/
├── alembic.ini                    # Alembic configuration
├── migrations/                    # Migration directory
│   ├── env.py                     # Migration environment
│   ├── script.py.mako             # Migration template
│   ├── README                     # Alembic documentation
│   └── versions/                  # Migration files
│       └── 84c63ddd2e42_initial_migration_users_fields_scans_.py
```

**Initial Migration:**
- **Revision ID:** 84c63ddd2e42
- **Description:** Creates users, fields, scans, prescriptions tables
- **Tables:** users, fields, scans, prescriptions
- **Extensions:** PostGIS (for geospatial data)
- **Indexes:** Composite indexes for common queries

### Migration Commands

**1. Check Current Database Version**
```powershell
# Activate virtual environment first
.\venv\Scripts\Activate.ps1

# Show current migration version
alembic current
```

**2. Show Migration History**
```powershell
# List all migrations
alembic history

# Show detailed history with descriptions
alembic history --verbose
```

**3. Apply Migrations (Upgrade)**
```powershell
# Upgrade to latest version
alembic upgrade head

# Upgrade one version forward
alembic upgrade +1

# Upgrade to specific revision
alembic upgrade 84c63ddd2e42
```

**4. Rollback Migrations (Downgrade)**
```powershell
# Downgrade one version
alembic downgrade -1

# Downgrade to specific revision
alembic downgrade 84c63ddd2e42

# Downgrade to beginning (drop all tables)
alembic downgrade base
```

**5. Show SQL Without Executing**
```powershell
# Show SQL for upgrade
alembic upgrade head --sql

# Show SQL for downgrade
alembic downgrade -1 --sql
```

**6. Create New Migration**
```powershell
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Description of changes"

# Create empty migration (manual)
alembic revision -m "Description of changes"
```

**7. Show Pending Migrations**
```powershell
# Show what migrations need to be applied
alembic current
alembic history
```

### Production Deployment Workflow

**Step 1: Backup Database**
```powershell
# Create database backup before migration
pg_dump -h localhost -U nutriplot_user -d nutriplot_prod > backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').sql
```

**Step 2: Test Migration Locally**
```powershell
# 1. Create test database
createdb nutriplot_test

# 2. Update .env with test database
# DATABASE_URL=postgresql://user:password@localhost:5432/nutriplot_test

# 3. Run migration
alembic upgrade head

# 4. Verify tables created
psql -d nutriplot_test -c "\dt"

# 5. Test downgrade
alembic downgrade base

# 6. Test upgrade again
alembic upgrade head
```

**Step 3: Deploy to Production**
```powershell
# 1. Set production environment
$env:DATABASE_URL = "postgresql://user:password@prod-db:5432/nutriplot_prod"

# 2. Check current version
alembic current

# 3. Apply migrations
alembic upgrade head

# 4. Verify success
alembic current
```

### Migration Best Practices

**1. Always Backup Before Migrating**
```bash
# PostgreSQL backup
pg_dump -h hostname -U username -d database > backup.sql

# Restore if needed
psql -h hostname -U username -d database < backup.sql
```

**2. Test Migrations Locally First**
- Create test database
- Run upgrade
- Test downgrade
- Run upgrade again
- Verify application works

**3. Review Auto-Generated Migrations**
```python
# Always review migrations before applying
# Check for:
# - Data loss operations (DROP COLUMN, DROP TABLE)
# - Missing indexes
# - Incorrect data types
# - Foreign key constraints
```

**4. Handle Data Migrations Separately**
```python
# Example: Migrate existing data
def upgrade():
    # 1. Add new column (nullable)
    op.add_column('users', sa.Column('new_field', sa.String(100), nullable=True))
    
    # 2. Migrate data
    connection = op.get_bind()
    connection.execute(
        sa.text("UPDATE users SET new_field = old_field WHERE old_field IS NOT NULL")
    )
    
    # 3. Make non-nullable if needed
    op.alter_column('users', 'new_field', nullable=False)
```

**5. Use Transactions**
```python
# Alembic uses transactions by default
# For complex migrations, use explicit transactions:
def upgrade():
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('new_field', sa.String(100)))
        batch_op.drop_column('old_field')
```

### Troubleshooting

**Issue: Migration Fails Midway**
```powershell
# Check database state
alembic current

# Manually fix database
psql -d nutriplot_prod

# Mark migration as complete (if SQL already applied)
alembic stamp head
```

**Issue: Migrations Out of Sync**
```powershell
# Check database version
alembic current

# Check code version
alembic history

# Stamp database to match code
alembic stamp 84c63ddd2e42
```

**Issue: Need to Skip Migration**
```powershell
# Downgrade before problematic migration
alembic downgrade <previous_revision>

# Skip to after problematic migration
alembic stamp <next_revision>
```

**Issue: PostGIS Not Installed**
```sql
-- Connect to database as superuser
psql -d nutriplot_prod

-- Install PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- Verify installation
SELECT PostGIS_Version();
```

---

## Phase 17.3: Deployment Scripts

### Files Created

#### 1. `start.py` - Enhanced Production Launcher

**Purpose:** Flexible server launcher supporting development and production modes

**Key Features:**
- Environment selection (development/production)
- Pre-flight validation checks
- Migration status verification
- Worker configuration
- Custom host/port settings

**Usage:**
```powershell
# Development mode (default)
python start.py

# Production mode
python start.py --env production

# Custom worker count
python start.py --env production --workers 8

# Custom port
python start.py --port 8080

# Skip validation checks
python start.py --env production --no-checks
```

**Pre-flight Checks:**
- ✅ Python dependencies installed
- ✅ Environment file exists and configured
- ✅ Database migrations up to date
- ✅ Production-specific validations (DEBUG=False, secure JWT key)

**Output Example:**
```
============================================================
NutriPlot AI Backend - PRODUCTION Mode
============================================================

✅ Python dependencies installed
✅ .env.production file configured
✅ Database migrations up to date (84c63ddd)

============================================================
✅ All checks passed! Starting server...
============================================================

🚀 Production Mode:
   Workers: 4 (CPUs: 8)
   Host: 0.0.0.0
   Port: 8000
   Environment: .env.production
   Hot Reload: Disabled
   Log Level: warning

📍 API: http://0.0.0.0:8000
📚 Docs: http://0.0.0.0:8000/docs
❤️  Health: http://0.0.0.0:8000/api/v1/health
📊 Metrics: http://0.0.0.0:8000/api/v1/metrics

Press Ctrl+C to stop the server
```

#### 2. `deployment/nutriplot-api.service` - Systemd Service

**Purpose:** Linux systemd service for production deployment

**Key Features:**
- Automatic restart on failure
- Proper dependency ordering (waits for PostgreSQL)
- Security hardening (NoNewPrivileges, ProtectSystem)
- Resource limits
- Journal logging
- Dedicated user/group

**Installation:**
```bash
# Copy service file
sudo cp deployment/nutriplot-api.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Enable auto-start
sudo systemctl enable nutriplot-api

# Start service
sudo systemctl start nutriplot-api

# Check status
sudo systemctl status nutriplot-api

# View logs
sudo journalctl -u nutriplot-api -f
```

**Service Configuration:**
```ini
[Service]
Type=exec
User=nutriplot
Group=nutriplot
WorkingDirectory=/var/www/nutriplot-backend
EnvironmentFile=/var/www/nutriplot-backend/.env.production
ExecStart=/var/www/nutriplot-backend/venv/bin/python start.py --env production --workers 4
Restart=always
```

#### 3. `deployment/nutriplot-api.conf` - Supervisor Configuration

**Purpose:** Cross-platform process manager (Linux, macOS, Windows)

**Key Features:**
- Works on multiple operating systems
- Automatic restart
- File-based logging with rotation
- Web UI support
- Process priority control

**Installation:**
```bash
# Install supervisor
pip install supervisor

# Copy config
sudo cp deployment/nutriplot-api.conf /etc/supervisor/conf.d/

# Reload supervisor
sudo supervisorctl reread
sudo supervisorctl update

# Start service
sudo supervisorctl start nutriplot-api

# Check status
sudo supervisorctl status nutriplot-api

# View logs
sudo supervisorctl tail -f nutriplot-api
```

**Configuration:**
```ini
[program:nutriplot-api]
command=/var/www/nutriplot-backend/venv/bin/python start.py --env production --workers 4
directory=/var/www/nutriplot-backend
user=nutriplot
autostart=true
autorestart=true
stdout_logfile=/var/log/nutriplot/api.log
```

#### 4. `deployment/Dockerfile` - Container Image

**Purpose:** Docker container for isolated deployment

**Key Features:**
- Multi-stage build (optimized size)
- Non-root user for security
- Health check included
- Automatic migrations on startup
- Production-ready defaults

**Build and Run:**
```bash
# Build image
docker build -t nutriplot-api:latest -f deployment/Dockerfile .

# Run container
docker run -d \
  --name nutriplot-api \
  -p 8000:8000 \
  --env-file .env.production \
  nutriplot-api:latest

# View logs
docker logs -f nutriplot-api

# Execute commands
docker exec -it nutriplot-api alembic current
```

#### 5. `deployment/docker-compose.yml` - Complete Stack

**Purpose:** Multi-container deployment with database

**Services:**
- `db` - PostgreSQL 15 with PostGIS 3.3
- `api` - NutriPlot AI Backend (4 workers)
- Optional: `nginx` - Reverse proxy
- Optional: `redis` - Cache/sessions

**Usage:**
```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Database backup
docker-compose exec db pg_dump -U nutriplot_user nutriplot_prod > backup.sql
```

**Environment Variables:**
Create `.env` file:
```env
DB_PASSWORD=your_secure_password
JWT_SECRET_KEY=your_secure_jwt_secret
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_key
CORS_ORIGINS=https://yourdomain.com
SENTRY_DSN=https://xxx@sentry.io/xxx
```

#### 6. `deployment/init-db.sql` - Database Initialization

**Purpose:** PostgreSQL setup script for first-time deployment

**Features:**
- Enable PostGIS extension
- Create database user with privileges
- Performance optimizations
- Connection settings

**Usage:** Automatically runs on first database creation in Docker Compose

#### 7. `deployment/README.md` - Deployment Guide

**Purpose:** Comprehensive deployment documentation

**Contents:**
- Quick start for all deployment methods
- Configuration file reference
- Monitoring and troubleshooting
- Security checklist
- Command reference

### Deployment Methods Comparison

| Method | Best For | Pros | Cons |
|--------|----------|------|------|
| **Docker Compose** | Development, small production | Easy setup, includes database, portable | Requires Docker |
| **Systemd** | Linux production servers | Native integration, reliable | Linux only |
| **Supervisor** | Cross-platform production | Works everywhere, web UI | Extra dependency |
| **Manual start.py** | Testing, local development | Simple, direct control | Not production-ready |

### Health Check Endpoint

**Endpoint:** `GET /api/v1/health`

**Purpose:** Monitor system status for load balancers and monitoring tools

**Response:**
```json
{
  "status": "healthy",
  "service": "nutriplot-api",
  "version": "1.0.0",
  "timestamp": "2026-02-12T14:30:00Z",
  "supabase_configured": true,
  "database": {
    "status": "connected",
    "postgresql_version": "PostgreSQL 15.1"
  },
  "ml_model": {
    "loaded": true,
    "version": "1.0.0",
    "num_classes": 10
  },
  "monitoring": {
    "logging_enabled": true,
    "sentry_enabled": true,
    "performance_tracking": true
  }
}
```

**Status Values:**
- `healthy` - All systems operational
- `degraded` - Some systems down but API functional
- `unhealthy` - Critical systems down

**Use Cases:**
- Kubernetes liveness/readiness probes
- Load balancer health checks
- Uptime monitoring (UptimeRobot, Pingdom)
- Deployment validation

### Worker Configuration

**Recommended Workers:** `2-4 × CPU cores`

**Examples:**
- 2 CPUs → 4-8 workers
- 4 CPUs → 8-16 workers
- 8 CPUs → 16-32 workers

**Configuration:**

```bash
# start.py
python start.py --env production --workers 16

# Systemd
ExecStart=.../python start.py --env production --workers 16

# Supervisor
command=.../python start.py --env production --workers 16

# Docker Compose
environment:
  WORKERS: "16"

# Direct uvicorn
uvicorn main:app --workers 16
```

**Worker Memory:** Each worker uses ~150-300MB RAM

**Load Testing:**
```bash
# Install locust
pip install locust

# Run load test
locust -f tests/load_test.py --host http://localhost:8000

# Or use Apache Bench
ab -n 1000 -c 10 http://localhost:8000/api/v1/health
```

---

## Production Startup

### Manual Startup

**Development:**
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run with development settings
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Production:**
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Load production environment
$env:ENV_FILE = ".env.production"

# Run with production settings (single worker)
uvicorn main:app --host 0.0.0.0 --port 8000

# Run with multiple workers (recommended)
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Start Script

**Update start.py to support environment selection:**
```python
import argparse
import os

parser = argparse.ArgumentParser()
parser.add_argument('--env', choices=['development', 'production'], default='development')
args = parser.parse_args()

if args.env == 'production':
    os.environ['ENV_FILE'] = '.env.production'

# Then start uvicorn
```

**Usage:**
```powershell
# Development
python start.py --env development

# Production
python start.py --env production
```

### Using Process Manager (Production)

**Option 1: Systemd (Linux)**
```ini
# /etc/systemd/system/nutriplot-api.service
[Unit]
Description=NutriPlot AI API
After=network.target

[Service]
Type=exec
User=nutriplot
Group=nutriplot
WorkingDirectory=/var/www/nutriplot-backend
Environment="PATH=/var/www/nutriplot-backend/venv/bin"
EnvironmentFile=/var/www/nutriplot-backend/.env.production
ExecStart=/var/www/nutriplot-backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

**Option 2: Supervisor (Linux/Windows)**
```ini
# /etc/supervisor/conf.d/nutriplot-api.conf
[program:nutriplot-api]
command=/var/www/nutriplot-backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
directory=/var/www/nutriplot-backend
environment=ENV_FILE=".env.production"
autostart=true
autorestart=true
stderr_logfile=/var/log/nutriplot/api.err.log
stdout_logfile=/var/log/nutriplot/api.out.log
```

**Option 3: Docker (Recommended)**
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run migrations and start server
CMD alembic upgrade head && \
    uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Security Checklist

**Before Production Deployment:**

- [ ] Generate strong JWT_SECRET_KEY (64+ characters)
- [ ] Set DEBUG=False
- [ ] Configure production DATABASE_URL with SSL
- [ ] Restrict CORS_ORIGINS to production domains only
- [ ] Enable Sentry for error tracking
- [ ] Set LOG_LEVEL to WARNING or ERROR
- [ ] Use HTTPS for all endpoints
- [ ] Enable PostgreSQL SSL/TLS connections
- [ ] Restrict database user permissions
- [ ] Set up firewall rules (allow only necessary ports)
- [ ] Configure rate limiting
- [ ] Set secure file permissions on .env.production (chmod 600)
- [ ] Use environment variables, never commit secrets
- [ ] Enable database backups
- [ ] Set up monitoring and alerts

---

## Monitoring Production Health

**1. Health Check Endpoint**
```bash
curl http://your-domain.com/api/v1/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "monitoring": {
    "logging_enabled": true,
    "sentry_enabled": true
  }
}
```

**2. Metrics Endpoint**
```bash
curl http://your-domain.com/api/v1/metrics
```

**Expected Response:**
```json
{
  "total_requests": 15234,
  "total_errors": 45,
  "error_rate_percent": 0.29,
  "avg_response_time_ms": 142
}
```

**3. Sentry Dashboard**
- Monitor real-time errors
- Track performance metrics
- Set up alerts for critical issues

---

## Key Takeaways

**What Was Accomplished:**
- ✅ Production environment template with security best practices
- ✅ Alembic migration system configured
- ✅ Initial migration for all database tables
- ✅ Complete migration command documentation
- ✅ Enhanced start.py with dev/production modes
- ✅ Systemd service for Linux production servers
- ✅ Supervisor configuration for cross-platform deployment
- ✅ Docker and Docker Compose setup
- ✅ Database initialization scripts
- ✅ Health check and metrics endpoints
- ✅ Worker configuration and monitoring
- ✅ Deployment workflow and security checklist

**Benefits:**
- **Version Control:** Track database schema changes with migrations
- **Rollback:** Easily revert database changes if needed
- **Team Collaboration:** Share database changes via migration files
- **Environment Separation:** Clear dev vs production configuration
- **Security:** Production-ready defaults and security checklist
- **Flexibility:** Multiple deployment methods (systemd, supervisor, Docker)
- **Monitoring:** Built-in health checks and performance metrics
- **Automation:** Pre-flight checks and automatic migrations

**Production Ready:**
- Database migrations automated with Alembic
- Environment-specific configuration (.env vs .env.production)
- Multiple deployment options:
  - **Systemd** - Linux production servers
  - **Supervisor** - Cross-platform process management
  - **Docker** - Containerized deployment
  - **Docker Compose** - Complete stack with database
- Health monitoring endpoints (/health, /metrics)
- Security best practices documented
- Worker auto-scaling recommendations
- Automatic restart on failure
- Structured logging and error tracking

**Deployment Files Created:**
- `start.py` - Enhanced production launcher (320 lines)
- `deployment/nutriplot-api.service` - Systemd configuration
- `deployment/nutriplot-api.conf` - Supervisor configuration
- `deployment/Dockerfile` - Container image
- `deployment/docker-compose.yml` - Complete stack
- `deployment/init-db.sql` - Database initialization
- `deployment/README.md` - Deployment documentation

---

**Last Updated:** February 12, 2026  
**Phase 17 Completed:** February 12, 2026  
**Implemented by:** Person 1 (Backend API Engineer)
