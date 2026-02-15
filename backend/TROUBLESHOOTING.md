# NutriPlot AI - Troubleshooting Guide

**Common Issues and Solutions for Backend API**

---

## Table of Contents

- [Installation Issues](#installation-issues)
- [Database Issues](#database-issues)
- [Authentication Issues](#authentication-issues)
- [API Issues](#api-issues)
- [ML Model Issues](#ml-model-issues)
- [File Upload Issues](#file-upload-issues)
- [Performance Issues](#performance-issues)
- [Testing Issues](#testing-issues)
- [Deployment Issues](#deployment-issues)

---

## Installation Issues

### Issue: TensorFlow Installation Fails

**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement tensorflow==2.20.0
```

**Cause:** TensorFlow 2.20.0 may not be available for your platform or Python version.

**Solution:**
```powershell
# Option 1: Use compatible version
pip install tensorflow==2.19.0

# Option 2: Use latest stable
pip install tensorflow

# Option 3: CPU-only version (smaller)
pip install tensorflow-cpu
```

**Update config.py if needed:**
```python
# backend/config.py
ML_MODEL_PATH = "path/to/your/model.h5"
```

---

### Issue: PostGIS Extension Not Found

**Symptoms:**
```
sqlalchemy.exc.ProgrammingError: (psycopg2.errors.UndefinedFile) 
could not open extension control file "...postgis.control"
```

**Cause:** PostGIS extension not installed in PostgreSQL.

**Solution:**

**Option 1 - Supabase (Cloud):**
```sql
-- Already enabled by default
-- Verify in Supabase Dashboard → Database → Extensions
```

**Option 2 - Local PostgreSQL:**
```powershell
# Install PostGIS (Windows)
# Download from: https://postgis.net/windows_downloads/

# Then in psql:
psql -U postgres -d nutriplot_db
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
```

**Option 3 - Docker:**
```yaml
# docker-compose.yml
services:
  db:
    image: postgis/postgis:15-3.3
    environment:
      POSTGRES_DB: nutriplot_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
```

---

### Issue: Python Version Incompatibility

**Symptoms:**
```
ERROR: Package 'fastapi' requires a different Python: 3.8.0 not in '>=3.11'
```

**Cause:** Python version too old.

**Solution:**
```powershell
# Check Python version
python --version

# Required: Python 3.11+
# Download from: https://www.python.org/downloads/

# Create virtual environment with correct version
py -3.11 -m venv venv
```

---

## Database Issues

### Issue: Database Connection Fails

**Symptoms:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Diagnosis:**
```python
# Test database connection
python -c "from utils.database import engine; print(engine.connect())"
```

**Solutions:**

**Check 1 - Environment Variables:**
```powershell
# Verify .env file
cat .env | findstr DATABASE_URL

# Should look like:
# DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

**Check 2 - Database Running:**
```powershell
# Supabase: Check dashboard status

# Local PostgreSQL:
pg_ctl status

# Docker:
docker ps | findstr postgres
```

**Check 3 - Firewall:**
```powershell
# Test connection
telnet your-db-host.supabase.co 5432

# Or use psql
psql "postgresql://user:pass@host:5432/dbname"
```

**Check 4 - SSL Mode:**
```python
# config.py - Add sslmode for Supabase
DATABASE_URL = "postgresql://...?sslmode=require"
```

---

### Issue: Migration Fails

**Symptoms:**
```
sqlalchemy.exc.ProgrammingError: relation "users" already exists
```

**Cause:** Database tables already exist from previous migration.

**Solution:**

**Option 1 - Development (Drop all):**
```python
# Drop all tables and recreate
from utils.database import Base, engine
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
```

**Option 2 - Production (Careful!):**
```sql
-- Backup first
pg_dump -U postgres nutriplot_db > backup.sql

-- Drop specific table
DROP TABLE IF EXISTS users CASCADE;

-- Then rerun migration
```

---

### Issue: Geospatial Query Fails

**Symptoms:**
```
sqlalchemy.exc.ProgrammingError: function st_area(geometry) does not exist
```

**Cause:** PostGIS extension not enabled or wrong SRID.

**Solution:**
```sql
-- Enable PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- Verify spatial functions
SELECT PostGIS_Version();

-- Check field boundaries
SELECT id, ST_GeometryType(boundary), ST_SRID(boundary) 
FROM fields LIMIT 5;

-- Should return SRID 4326 (WGS84)
```

---

## Authentication Issues

### Issue: Token Verification Fails

**Symptoms:**
```
401 Unauthorized: {"detail": "Invalid authentication credentials"}
```

**Diagnosis:**
```python
# Test token manually
from utils.auth_middleware import get_current_user
from utils.supabase_client import get_supabase_client

token = "your-token-here"
supabase = get_supabase_client()
user = supabase.auth.get_user(token)
print(user)
```

**Solutions:**

**Check 1 - Token Format:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
                 ↑
            Space after "Bearer"
```

**Check 2 - Token Expiry:**
```python
# Tokens expire after 3600 seconds (1 hour)
# Client must refresh using refresh_token
```

**Check 3 - Supabase Keys:**
```powershell
# Verify .env
cat .env | findstr SUPABASE

# Should have:
# SUPABASE_URL=https://xxx.supabase.co
# SUPABASE_KEY=eyJhbGc...  (anon/service_role key)
```

---

### Issue: Google OAuth Fails

**Symptoms:**
```
400 Bad Request: {"error": "invalid_request"}
```

**Solution:**
```
1. Supabase Dashboard → Authentication → Providers → Google
2. Enable Google provider
3. Add authorized redirect URI:
   - http://localhost:8000/auth/callback (dev)
   - https://your-domain.com/auth/callback (prod)
4. Add client ID and secret from Google Cloud Console
5. Update frontend redirect URL
```

---

## API Issues

### Issue: 422 Validation Error

**Symptoms:**
```json
{
  "detail": [
    {
      "loc": ["body", "crop_type"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Cause:** Missing or invalid request body fields.

**Solution:**
```python
# Check API documentation
# GET http://localhost:8000/docs

# Ensure all required fields in request body
# Example for creating field:
{
  "name": "North Field",          # Required
  "crop_type": "wheat",           # Required
  "soil_type": "loam",            # Required
  "boundary": {                   # Required
    "type": "Polygon",
    "coordinates": [[[...]]]
  }
}
```

---

### Issue: 429 Rate Limit Exceeded

**Symptoms:**
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds."
}
```

**Cause:** Too many requests (10/min default).

**Solutions:**

**Development - Disable rate limiting:**
```python
# main.py - Comment out rate limiter
# @app.middleware("http")
# async def rate_limit_middleware(request: Request, call_next):
#     ...
```

**Production - Increase limits:**
```python
# config.py
RATE_LIMIT_REQUESTS = 100  # Default: 10
RATE_LIMIT_WINDOW = 60     # Seconds
```

---

### Issue: CORS Error

**Symptoms:**
```
Access to fetch at 'http://localhost:8000' from origin 'http://localhost:3000' 
has been blocked by CORS policy
```

**Solution:**
```python
# config.py - Add frontend URL to allowed origins
CORS_ORIGINS = [
    "http://localhost:3000",      # React dev server
    "http://localhost:5173",      # Vite dev server
    "https://your-frontend.com",  # Production
]
```

---

## ML Model Issues

### Issue: Model File Not Found

**Symptoms:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'models/nutrient_model.h5'
```

**Solution:**
```powershell
# Check model path
ls models/

# Update config if needed
# config.py
ML_MODEL_PATH = "path/to/your/model.h5"

# Or download model (if available)
# curl -o models/nutrient_model.h5 https://your-model-url.com/model.h5
```

---

### Issue: Prediction Fails

**Symptoms:**
```
ValueError: Input 0 of layer model is incompatible with the layer
```

**Cause:** Image preprocessing doesn't match model input shape.

**Solution:**
```python
# Check model input shape
from services.ml_engine import MLEngine
engine = MLEngine()
print(engine.model.input_shape)  # Should be (None, 224, 224, 3)

# Ensure image is resized correctly
# services/ml_engine.py
img = img.resize((224, 224))  # Must match model input
```

---

### Issue: Low Confidence Scores

**Symptoms:**
```json
{
  "confidence_score": 0.12,
  "predicted_deficiency": "Unknown"
}
```

**Causes & Solutions:**

**1. Poor Image Quality:**
```
- Use high-resolution images (min 800x600)
- Good lighting
- Clear view of crop/leaves
```

**2. Model Not Trained on Crop Type:**
```python
# Check supported crops
# Only analyze crops model was trained on
SUPPORTED_CROPS = ["wheat", "rice", "corn"]
```

**3. Threshold Too High:**
```python
# services/ml_engine.py
CONFIDENCE_THRESHOLD = 0.3  # Lower to 0.3 or 0.4
```

---

## File Upload Issues

### Issue: File Upload Fails

**Symptoms:**
```
413 Payload Too Large
```

**Solution:**
```python
# config.py - Increase max file size
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB (default: 5MB)
```

---

### Issue: Invalid File Type

**Symptoms:**
```json
{
  "detail": "Invalid file type. Only JPEG and PNG images allowed."
}
```

**Solution:**
```python
# Allowed types: JPEG, PNG
# Check magic number, not just extension

# Valid uploads:
curl -F "image=@photo.jpg" ...
curl -F "image=@photo.png" ...

# Invalid:
curl -F "image=@document.pdf" ...  # ❌
```

---

### Issue: Supabase Storage Upload Fails

**Symptoms:**
```
StorageException: Bucket not found
```

**Solution:**
```
1. Supabase Dashboard → Storage
2. Create bucket: "field-scans"
3. Set permissions:
   - INSERT: authenticated users
   - SELECT: authenticated users
   - UPDATE: authenticated users (owner only)
   - DELETE: authenticated users (owner only)
4. Update config if bucket name different
```

---

## Performance Issues

### Issue: Slow API Response

**Diagnosis:**
```python
# Add timing to endpoints
import time

start = time.time()
result = await some_operation()
print(f"Operation took {time.time() - start:.2f}s")
```

**Common Causes:**

**1. N+1 Query Problem:**
```python
# ❌ Bad - N+1 queries
fields = db.query(Field).all()
for field in fields:
    scans = db.query(Scan).filter(Scan.field_id == field.id).all()

# ✅ Good - Single query with join
fields = db.query(Field).options(joinedload(Field.scans)).all()
```

**2. Missing Database Index:**
```sql
-- Add indexes for filtered/sorted columns
CREATE INDEX idx_scans_created_at ON scans(created_at DESC);
CREATE INDEX idx_fields_user_id ON fields(user_id);
```

**3. Large Response Payloads:**
```python
# Add pagination
@app.get("/fields")
async def get_fields(page: int = 1, page_size: int = 10):
    offset = (page - 1) * page_size
    fields = db.query(Field).offset(offset).limit(page_size).all()
```

**4. Synchronous Operations:**
```python
# Use async where beneficial
async def upload_image(file):
    async with httpx.AsyncClient() as client:
        await client.post(...)
```

---

### Issue: High Memory Usage

**Cause:** Loading large images into memory.

**Solution:**
```python
# Stream file uploads
# Don't load entire file into memory

# Limit concurrent uploads
# Use worker processes with memory limits
```

---

## Testing Issues

### Issue: Tests Fail with Database Error

**Symptoms:**
```
sqlalchemy.exc.InvalidRequestError: Table 'users' is already defined
```

**Cause:** Test database not properly isolated.

**Solution:**
```python
# conftest.py - Use separate test database
@pytest.fixture
def test_db():
    from utils.database import Base, engine
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
```

---

### Issue: Test Coverage Not Generated

**Symptoms:**
```
Coverage data not found
```

**Solution:**
```powershell
# Install coverage
pip install coverage pytest-cov

# Run with coverage
pytest --cov=. --cov-report=html

# View report
start htmlcov/index.html
```

---

## Deployment Issues

### Issue: Environment Variables Not Loaded

**Symptoms:**
```
KeyError: 'DATABASE_URL'
```

**Cause:** .env file not loaded in production.

**Solution:**

**Option 1 - Set directly:**
```powershell
# Windows
set DATABASE_URL=postgresql://...
set SUPABASE_URL=https://...

# Linux
export DATABASE_URL=postgresql://...
```

**Option 2 - Use platform env vars:**
```
# AWS Elastic Beanstalk
# Configuration → Software → Environment properties

# Heroku
heroku config:set DATABASE_URL=postgresql://...

# Docker
docker run -e DATABASE_URL=postgresql://...
```

---

### Issue: Port Already in Use

**Symptoms:**
```
OSError: [WinError 10048] Only one usage of each socket address is normally permitted
```

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F

# Or use different port
uvicorn main:app --port 8001
```

---

## Debugging Tips

### Enable Debug Logging

```python
# config.py
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# In services
import logging
logger = logging.getLogger(__name__)
logger.debug(f"Processing scan {scan_id}")
```

### Use Interactive Debugger

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use debugpy (VS Code)
import debugpy
debugpy.listen(5678)
debugpy.wait_for_client()
```

### Check API Logs

```powershell
# Run with verbose output
uvicorn main:app --log-level debug

# Save logs to file
uvicorn main:app --log-level debug > app.log 2>&1
```

---

## Getting Help

**Still stuck? Try these:**

1. **Check Documentation:**
   - [API_EXAMPLES.md](./API_EXAMPLES.md) - Complete API usage guide
   - [ENVIRONMENT_VARIABLES.md](./ENVIRONMENT_VARIABLES.md) - Configuration reference
   - [ARCHITECTURE.md](./ARCHITECTURE.md) - System architecture
   - [README.md](./README.md) - Setup guide

2. **Test API Directly:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Run Tests:**
   ```powershell
   pytest -v --tb=short
   ```

4. **Check Database:**
   ```sql
   -- Connect to database
   psql DATABASE_URL
   
   -- Check tables
   \dt
   
   -- Check data
   SELECT * FROM users LIMIT 5;
   ```

5. **Contact Team:**
   - Backend Lead (Person 1)
   - Database Team (Person 2)
   - Frontend Team (Person 3)

---

**Last Updated:** February 12, 2026  
**Version:** 1.0.0  
**Maintained by:** Backend Team (Person 1)
