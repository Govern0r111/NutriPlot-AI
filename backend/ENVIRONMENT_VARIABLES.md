# Environment Variables Documentation

Complete guide to all environment variables required for NutriPlot AI backend.

## Table of Contents
- [Required Variables](#required-variables)
- [Optional Variables](#optional-variables)
- [Configuration by Environment](#configuration-by-environment)
- [Security Considerations](#security-considerations)

---

## Required Variables

### Database Configuration

#### `DATABASE_URL`
PostgreSQL database connection string with PostGIS support.

**Format:** `postgresql://user:password@host:port/database`

**Examples:**
```bash
# Local development
DATABASE_URL=postgresql://postgres:password@localhost:5432/nutriplot_dev

# Supabase
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.xxx.supabase.co:5432/postgres

# Production with connection pooling
DATABASE_URL=postgresql://user:password@db.example.com:5432/nutriplot_prod?sslmode=require
```

**Notes:**
- Must support PostGIS extension
- SSL mode recommended for production (`?sslmode=require`)
- Connection pooling supported via query parameters

---

### Supabase Configuration

#### `SUPABASE_URL`
Your Supabase project URL.

**Format:** `https://[PROJECT_ID].supabase.co`

**Example:**
```bash
SUPABASE_URL=https://abcdefgh12345678.supabase.co
```

**Where to find:** Supabase Dashboard → Settings → API

#### `SUPABASE_KEY`
Supabase service role key (backend use only).

**Example:**
```bash
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6...
```

**Where to find:** Supabase Dashboard → Settings → API → Service Role Key

**Security:** 
- Use service_role key for backend
- NEVER expose in frontend or commit to git
- Rotate regularly

#### `SUPABASE_STORAGE_URL` *(optional)*
Custom storage URL if not using default.

**Default:** Derived from `SUPABASE_URL`

---

### Authentication Configuration

#### `JWT_SECRET_KEY`
Secret key for signing JWT tokens (if not using Supabase auth).

**Example:**
```bash
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production-min-32-chars
```

**Generation:**
```bash
# Linux/Mac
openssl rand -hex 32

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

**Requirements:**
- Minimum 32 characters
- Use cryptographically secure random generator
- Must be same across all instances (for load balancing)
- Change on security breach

#### `JWT_ALGORITHM`
Algorithm for JWT token signing.

**Default:** `HS256`

**Options:** `HS256`, `RS256`

```bash
JWT_ALGORITHM=HS256
```

#### `JWT_EXPIRATION_HOURS`
Token expiration time in hours.

**Default:** `24`

**Recommended:**
- Development: 24 hours
- Production: 1-4 hours (with refresh token)

```bash
JWT_EXPIRATION_HOURS=24
```

---

### OAuth Configuration (Optional)

#### `GOOGLE_CLIENT_ID`
Google OAuth 2.0 client ID.

**Example:**
```bash
GOOGLE_CLIENT_ID=123456789-abcdefg.apps.googleusercontent.com
```

**Setup:** Google Cloud Console → APIs & Services → Credentials

#### `GOOGLE_CLIENT_SECRET`
Google OAuth 2.0 client secret.

**Example:**
```bash
GOOGLE_CLIENT_SECRET=GOCSPX-abc123def456
```

**Security:** Never commit to git

---

### CORS Configuration

#### `CORS_ORIGINS`
Comma-separated list of allowed frontend origins.

**Format:** `origin1,origin2,origin3`

**Examples:**
```bash
# Development
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Production
CORS_ORIGINS=https://nutriplot.ai,https://app.nutriplot.ai

# Mixed (dev + prod)
CORS_ORIGINS=http://localhost:3000,https://nutriplot.ai
```

**Security:**
- No wildcards (`*`) in production
- Include protocol (http/https)
- No trailing slashes
- Match exact frontend URLs

---

## Optional Variables

### ML Model Configuration

#### `MODEL_PATH`
Path to TensorFlow model file.

**Default:** `../ml/models/nutriplot_model_v1.h5`

**Recommended (Render with rootDir=backend):**
```bash
MODEL_PATH=../ml/models/nutriplot_model_v1.h5
```

#### `ML_MODEL_PATH` *(optional alias)*
Backward-compatible alias for `MODEL_PATH`. If both are provided, `ML_MODEL_PATH` takes precedence.

#### `REQUIRE_REAL_MODEL`
If `true`, startup fails when model file is missing (prevents random placeholder predictions in production).

**Default:** `false` (but production behavior should set this to `true`)

```bash
REQUIRE_REAL_MODEL=true
```

#### `ML_CONFIDENCE_THRESHOLD`
Minimum confidence score to return prediction.

**Default:** `0.7` (70%)

**Range:** 0.0 - 1.0

```bash
ML_CONFIDENCE_THRESHOLD=0.75
```

---

### Storage Configuration

#### `MAX_UPLOAD_SIZE`
Maximum image upload size in bytes.

**Default:** `10485760` (10MB)

**Examples:**
```bash
MAX_UPLOAD_SIZE=10485760    # 10MB
MAX_UPLOAD_SIZE=5242880     # 5MB
MAX_UPLOAD_SIZE=20971520    # 20MB
```

#### `THUMBNAIL_SIZE`
Thumbnail dimensions (square).

**Default:** `300`

```bash
THUMBNAIL_SIZE=300   # 300x300 pixels
```

---

### Logging Configuration

#### `LOG_LEVEL`
Application logging level.

**Default:** `INFO`

**Options:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

```bash
# Development
LOG_LEVEL=DEBUG

# Production
LOG_LEVEL=INFO
```

#### `LOG_FORMAT`
Log message format.

**Default:** `json`

**Options:** `json`, `text`

```bash
LOG_FORMAT=json
```

---

### Application Configuration

#### `API_VERSION`
API version string.

**Default:** `1.0.0`

```bash
API_VERSION=1.0.0
```

#### `DEBUG`
Enable debug mode (development only).

**Default:** `false`

**Values:** `true`, `false`

```bash
# Development ONLY
DEBUG=true

# Production - MUST be false
DEBUG=false
```

**Warning:** Never enable in production (exposes sensitive data)

---

## Configuration by Environment

### Development (.env.development)

```bash
# Application
DEBUG=true
LOG_LEVEL=DEBUG
API_VERSION=1.0.0

# Database (local PostgreSQL)
DATABASE_URL=postgresql://postgres:password@localhost:5432/nutriplot_dev

# Supabase (development project)
SUPABASE_URL=https://dev-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Auth (development keys)
JWT_SECRET_KEY=dev-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS (local frontend)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Google OAuth (optional)
GOOGLE_CLIENT_ID=your-dev-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-dev-secret

# ML Model
ML_MODEL_PATH=./models/nutrient_deficiency_model.h5
ML_CONFIDENCE_THRESHOLD=0.7

# Storage
MAX_UPLOAD_SIZE=10485760
THUMBNAIL_SIZE=300
```

### Staging (.env.staging)

```bash
# Application
DEBUG=false
LOG_LEVEL=INFO
API_VERSION=1.0.0

# Database (staging)
DATABASE_URL=postgresql://user:pass@staging-db.example.com:5432/nutriplot_staging?sslmode=require

# Supabase (staging project)
SUPABASE_URL=https://staging-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Auth (staging keys)
JWT_SECRET_KEY=staging-secret-key-32-chars-minimum
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=4

# CORS (staging frontend)
CORS_ORIGINS=https://staging.nutriplot.ai

# Google OAuth
GOOGLE_CLIENT_ID=your-staging-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-staging-secret

# ML Model
ML_MODEL_PATH=/app/models/production_model_v2.h5
ML_CONFIDENCE_THRESHOLD=0.75

# Storage
MAX_UPLOAD_SIZE=10485760
THUMBNAIL_SIZE=300
```

### Production (.env.production)

```bash
# Application
DEBUG=false
LOG_LEVEL=WARNING
API_VERSION=1.0.0

# Database (production with SSL)
DATABASE_URL=postgresql://produser:secure-pass@prod-db.example.com:5432/nutriplot_prod?sslmode=require&pool_size=20

# Supabase (production project)
SUPABASE_URL=https://prod-project.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Auth (production - STRONG secret)
JWT_SECRET_KEY=production-super-secret-key-64-chars-minimum-abc123def456
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=1

# CORS (production domains only)
CORS_ORIGINS=https://nutriplot.ai,https://app.nutriplot.ai

# Google OAuth (production credentials)
GOOGLE_CLIENT_ID=your-prod-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-production-secret

# ML Model
ML_MODEL_PATH=/app/models/production_model_v3.h5
ML_CONFIDENCE_THRESHOLD=0.8

# Storage
MAX_UPLOAD_SIZE=10485760
THUMBNAIL_SIZE=300

# Monitoring (optional)
SENTRY_DSN=https://xxx@sentry.io/yyy
```

---

## Security Considerations

### 1. Secret Management

**DO:**
- ✅ Use environment variables for all secrets
- ✅ Use `.env` files for local development
- ✅ Use secret management service in production (AWS Secrets Manager, HashiCorp Vault)
- ✅ Rotate secrets regularly
- ✅ Use separate secrets for each environment

**DON'T:**
- ❌ Commit `.env` files to git
- ❌ Hard-code secrets in source code
- ❌ Share production secrets in Slack/email
- ❌ Reuse secrets across environments
- ❌ Use default/example secrets in production

### 2. .gitignore Configuration

Ensure your `.gitignore` includes:
```
.env
.env.*
!.env.example
*.env
```

### 3. Secret Rotation

**Rotation Schedule:**
- JWT_SECRET_KEY: Every 6 months or on breach
- SUPABASE_KEY: Every 6 months
- GOOGLE_CLIENT_SECRET: Every year
- DATABASE_URL password: Every 90 days

**Rotation Process:**
1. Generate new secret
2. Update in secret manager
3. Deploy new version
4. Verify functionality
5. Revoke old secret

### 4. Validation

**Required Variable Check:**
```python
# config.py
from pydantic import BaseSettings, validator

class Settings(BaseSettings):
    DATABASE_URL: str
    SUPABASE_URL: str
    SUPABASE_KEY: str
    JWT_SECRET_KEY: str
    
    @validator('JWT_SECRET_KEY')
    def validate_jwt_secret(cls, v):
        if len(v) < 32:
            raise ValueError('JWT_SECRET_KEY must be at least 32 characters')
        return v
    
    @validator('DATABASE_URL')
    def validate_database_url(cls, v):
        if not v.startswith('postgresql://'):
            raise ValueError('DATABASE_URL must be a PostgreSQL connection string')
        return v
```

### 5. Environment Detection

```python
import os

def is_production():
    return os.getenv('ENVIRONMENT') == 'production'

def is_development():
    return os.getenv('ENVIRONMENT', 'development') == 'development'

# Enforce production settings
if is_production():
    assert os.getenv('DEBUG', 'false').lower() == 'false', "DEBUG must be false in production"
    assert os.getenv('LOG_LEVEL') in ['WARNING', 'ERROR'], "Log level too verbose for production"
```

---

## Quick Setup

### 1. Copy Example File
```bash
cp .env.example .env
```

### 2. Edit Values
```bash
# Linux/Mac
nano .env

# Windows
notepad .env
```

### 3. Validate Configuration
```bash
python -c "from config import settings; print('✓ Configuration valid')"
```

### 4. Test Database Connection
```bash
python backend/test_db.py
```

---

## Troubleshooting

### "Missing environment variable"
- Ensure `.env` file exists in backend directory
- Check variable names match exactly (case-sensitive)
- Verify `.env` is in same directory as main.py

### "Database connection failed"
- Verify DATABASE_URL format
- Check database server is running
- Verify network connectivity
- Check authentication credentials
- Ensure PostGIS extension is enabled

### "Supabase authentication failed"
- Verify SUPABASE_URL and SUPABASE_KEY
- Check keys are from same project
- Ensure using service_role key (not anon key)

### "CORS errors in frontend"
- Add frontend URL to CORS_ORIGINS
- Include protocol (http:// or https://)
- Remove trailing slashes
- Restart backend after changes

---

## Additional Resources

- [Pydantic BaseSettings](https://pydantic-docs.helpmanual.io/usage/settings/)
- [12-Factor App Config](https://12factor.net/config)
- [Supabase Environment Variables](https://supabase.com/docs/guides/cli/config)
- [PostgreSQL Connection Strings](https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING)
