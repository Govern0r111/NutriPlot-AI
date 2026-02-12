# NutriPlot AI Backend - Deployment Configuration

This directory contains all deployment configurations for running NutriPlot AI backend in production environments.

## 📋 Contents

### Process Managers

- **`nutriplot-api.service`** - Systemd service configuration (Linux)
- **`nutriplot-api.conf`** - Supervisor configuration (cross-platform)

### Container Deployment

- **`Dockerfile`** - Docker container image definition
- **`docker-compose.yml`** - Complete stack with database
- **`init-db.sql`** - Database initialization script

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

**Prerequisites:**
- Docker 20.10+
- Docker Compose 2.0+

**Steps:**
```bash
# 1. Create .env file
cp ../.env.production .env
# Edit .env with your production values

# 2. Start services
docker-compose up -d

# 3. Run migrations
docker-compose exec api alembic upgrade head

# 4. Check health
curl http://localhost:8000/api/v1/health

# 5. View logs
docker-compose logs -f api
```

### Option 2: Systemd (Linux Production)

**Prerequisites:**
- Ubuntu/Debian/RHEL Linux
- PostgreSQL 15+ with PostGIS
- Python 3.11+
- Systemd

**Steps:**
```bash
# 1. Install application
sudo mkdir -p /var/www/nutriplot-backend
sudo cp -r ../* /var/www/nutriplot-backend/
cd /var/www/nutriplot-backend

# 2. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configure environment
cp .env.production /var/www/nutriplot-backend/.env.production
# Edit .env.production with your values

# 4. Create user
sudo useradd -r -s /bin/false nutriplot

# 5. Set permissions
sudo chown -R nutriplot:nutriplot /var/www/nutriplot-backend
sudo chmod 600 /var/www/nutriplot-backend/.env.production

# 6. Install systemd service
sudo cp deployment/nutriplot-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable nutriplot-api
sudo systemctl start nutriplot-api

# 7. Check status
sudo systemctl status nutriplot-api
sudo journalctl -u nutriplot-api -f
```

### Option 3: Supervisor (Cross-platform)

**Prerequisites:**
- Python 3.11+
- PostgreSQL 15+ with PostGIS
- Supervisor

**Steps:**
```bash
# 1. Install supervisor
pip install supervisor

# 2. Create config directory
sudo mkdir -p /etc/supervisor/conf.d

# 3. Copy config
sudo cp deployment/nutriplot-api.conf /etc/supervisor/conf.d/

# 4. Edit config to match your paths
sudo nano /etc/supervisor/conf.d/nutriplot-api.conf

# 5. Create logs directory
sudo mkdir -p /var/log/nutriplot
sudo chown $USER:$USER /var/log/nutriplot

# 6. Reload supervisor
sudo supervisorctl reread
sudo supervisorctl update

# 7. Start service
sudo supervisorctl start nutriplot-api

# 8. Check status
sudo supervisorctl status nutriplot-api
sudo supervisorctl tail -f nutriplot-api
```

### Option 4: Manual Start (Development/Testing)

**Prerequisites:**
- Python 3.11+
- PostgreSQL 15+ with PostGIS

**Steps:**
```bash
# 1. Activate virtual environment
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\Activate.ps1  # Windows

# 2. Run with start.py (recommended)
python start.py --env production --workers 4

# 3. Or run with uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🔧 Configuration Files

### Systemd Service (`nutriplot-api.service`)

**Location:** `/etc/systemd/system/nutriplot-api.service`

**Key Features:**
- Automatic restart on failure
- Runs as dedicated user
- Journal logging integration
- Resource limits
- Security hardening

**Commands:**
```bash
# Start
sudo systemctl start nutriplot-api

# Stop
sudo systemctl stop nutriplot-api

# Restart
sudo systemctl restart nutriplot-api

# Status
sudo systemctl status nutriplot-api

# Logs
sudo journalctl -u nutriplot-api -f

# Enable auto-start
sudo systemctl enable nutriplot-api
```

### Supervisor Config (`nutriplot-api.conf`)

**Location:** `/etc/supervisor/conf.d/nutriplot-api.conf`

**Key Features:**
- Cross-platform support (Linux, macOS, Windows)
- Automatic restart
- File-based logging
- Process priority control
- Web interface support

**Commands:**
```bash
# Status
supervisorctl status nutriplot-api

# Start
supervisorctl start nutriplot-api

# Stop
supervisorctl stop nutriplot-api

# Restart
supervisorctl restart nutriplot-api

# Logs
supervisorctl tail nutriplot-api
supervisorctl tail -f nutriplot-api

# Reload config
supervisorctl reread
supervisorctl update
```

### Docker Compose (`docker-compose.yml`)

**Services:**
- `db` - PostgreSQL 15 with PostGIS 3.3
- `api` - NutriPlot AI Backend (4 workers)
- Optional: `nginx` - Reverse proxy
- Optional: `redis` - Cache/sessions

**Key Features:**
- Automatic dependency management
- Health checks
- Volume persistence
- Network isolation
- Easy scaling

**Commands:**
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f
docker-compose logs -f api

# Rebuild API
docker-compose build api
docker-compose up -d api

# Run migrations
docker-compose exec api alembic upgrade head

# Database backup
docker-compose exec db pg_dump -U nutriplot_user nutriplot_prod > backup.sql

# Database restore
docker-compose exec -T db psql -U nutriplot_user nutriplot_prod < backup.sql

# Scale workers
docker-compose up -d --scale api=3
```

## 📊 Monitoring

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "nutriplot-api",
  "version": "1.0.0",
  "database": {"status": "connected"},
  "monitoring": {
    "logging_enabled": true,
    "sentry_enabled": true
  }
}
```

### Performance Metrics

```bash
curl http://localhost:8000/api/v1/metrics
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

### Log Locations

**Systemd:**
```bash
sudo journalctl -u nutriplot-api -f
sudo journalctl -u nutriplot-api --since "1 hour ago"
```

**Supervisor:**
```bash
tail -f /var/log/nutriplot/api.log
tail -f /var/log/nutriplot/api.error.log
```

**Docker:**
```bash
docker-compose logs -f api
docker logs -f nutriplot-api
```

**Application Logs:**
```bash
tail -f logs/nutriplot.log
```

## 🔒 Security Checklist

Before production deployment:

- [ ] Generate strong `JWT_SECRET_KEY` (64+ characters)
- [ ] Set `DEBUG=False` in environment
- [ ] Configure `DATABASE_URL` with SSL
- [ ] Restrict `CORS_ORIGINS` to production domains
- [ ] Set secure file permissions on `.env.production` (chmod 600)
- [ ] Use dedicated database user with minimal privileges
- [ ] Enable Sentry error tracking
- [ ] Set up firewall rules
- [ ] Configure HTTPS/TLS
- [ ] Enable database SSL connections
- [ ] Set up regular database backups
- [ ] Configure log rotation
- [ ] Set resource limits (systemd)

## 🐛 Troubleshooting

### Service Won't Start (Systemd)

```bash
# Check status
sudo systemctl status nutriplot-api

# View recent logs
sudo journalctl -u nutriplot-api -n 50

# Test manually
sudo -u nutriplot /var/www/nutriplot-backend/venv/bin/python start.py --env production
```

### Database Connection Errors

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -h localhost -U nutriplot_user -d nutriplot_prod

# Check DATABASE_URL in environment
grep DATABASE_URL .env.production
```

### Migration Issues

```bash
# Check current version
alembic current

# Show migration history
alembic history

# Upgrade to latest
alembic upgrade head

# Downgrade one version
alembic downgrade -1
```

### Docker Issues

```bash
# Check container logs
docker-compose logs api

# Inspect container
docker-compose exec api bash

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## 📚 Additional Resources

- **Setup Guide:** `../SETUP_GUIDE.md`
- **Deployment Guide:** `../PHASE_17_GUIDE.md`
- **API Documentation:** `http://localhost:8000/docs`
- **Project README:** `../README.md`

## 🆘 Support

For deployment issues:
1. Check logs first (see Log Locations above)
2. Verify environment variables
3. Test database connectivity
4. Review security checklist
5. Consult PHASE_17_GUIDE.md for detailed instructions

---

**Last Updated:** February 12, 2026  
**Deployment Configs Version:** 1.0.0
