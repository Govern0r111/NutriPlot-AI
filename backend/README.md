# NutriPlot AI - Backend API

**Intelligent Agricultural Field Management and AI-Powered Nutrient Deficiency Detection**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)
[![PostGIS](https://img.shields.io/badge/PostGIS-3.3+-orange.svg)](https://postgis.net/)
[![Tests](https://img.shields.io/badge/Tests-76%20Passing-success.svg)]()
[![Coverage](https://img.shields.io/badge/Coverage-70%25-green.svg)]()

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Development](#development)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

---

## 🌾 Overview

NutriPlot AI is a comprehensive REST API that combines geospatial field management with machine learning-powered nutrient deficiency detection. Farmers can manage agricultural fields with precise geospatial boundaries, upload crop leaf images for AI analysis, and receive automated fertilizer recommendations.


---

## ✨ Features

### 🗺️ Geospatial Field Management
- Create fields with polygon boundaries (GeoJSON compatible)
- Automatic area calculation in acres and hectares using PostGIS
- Spatial queries (find fields at location, nearby fields within radius)
- Support for multiple crops and soil types

### 📸 AI-Powered Deficiency Detection
- Upload leaf images via multipart/form-data
- Real-time ML inference using TensorFlow/MobileNetV2
- Detect 6+ nutrient deficiencies with confidence scoring
- Automatic image thumbnail generation (300x300px)
- Severity classification (mild/moderate/severe)

### 💊 Smart Prescription Engine
- Analyze field health from scan patterns
- Calculate fertilizer application rates per acre
- Cost estimation for treatments
- Application timing recommendations
- Safety guidelines and follow-up actions

### 🔐 Security & Quality
- JWT-based authentication via Supabase
- Google OAuth integration
- Rate limiting (5-100 requests/min by endpoint)
- Input validation and sanitization
- 76+ passing tests with 70%+ coverage
- Comprehensive error handling

---

## 🛠️ Tech Stack

**Core Framework:** FastAPI 0.115.0, Uvicorn 0.32.0, Pydantic 2.10.0  
**Database:** PostgreSQL 15+, PostGIS 3.3+, SQLAlchemy 2.0.36, GeoAlchemy2  
**Auth & Storage:** Supabase 2.9.0, GoTrue, PyJWT  
**ML & Images:** TensorFlow 2.20.0, NumPy, Pillow  
**Testing:** Pytest, Black, Pylint

---

## 🚀 Quick Start

### Prerequisites

- **Python:** 3.11+ (tested with 3.11, 3.12, 3.13)
- **PostgreSQL:** 15+ with PostGIS 3.3+ extension
- **Supabase Account:** For authentication and storage (free tier available)
- **Git:** For version control
- **pip:** 23.0+ (Python package manager)

### Installation

#### Step 1: Clone Repository
```powershell
git clone https://github.com/your-org/nutriplot-ai.git
cd nutriplot-ai/backend
```

#### Step 2: Create Virtual Environment
```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Windows CMD
python -m venv venv
venv\Scripts\activate.bat

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install all packages
pip install -r requirements.txt

# Verify installation
pip list | findstr fastapi  # Should show FastAPI 0.115.0
```

#### Step 4: Set Up Environment Variables

Create `.env` file in backend directory:

```powershell
# Copy template
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

Edit `.env` with your credentials:

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/nutriplot_db

# JWT Authentication
JWT_SECRET_KEY=your-super-secret-key-min-32-chars
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Supabase
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Storage
SUPABASE_BUCKET_NAME=field-scans

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Rate Limiting
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW=60

# ML Model
ML_MODEL_PATH=models/nutrient_model.h5
ML_CONFIDENCE_THRESHOLD=0.5
```

**See [ENVIRONMENT_VARIABLES.md](./ENVIRONMENT_VARIABLES.md) for complete configuration reference.**

#### Step 5: Set Up Database

**Option A: Supabase (Recommended for Cloud)**

1. Create project at https://supabase.com
2. Enable PostGIS extension:
   ```sql
   -- In SQL Editor (Supabase Dashboard)
   CREATE EXTENSION IF NOT EXISTS postgis;
   ```
3. Copy connection string to `DATABASE_URL` in `.env`

**Option B: Local PostgreSQL**

```powershell
# Install PostgreSQL + PostGIS
# Download from: https://www.postgresql.org/download/

# Create database
psql -U postgres
CREATE DATABASE nutriplot_db;
\c nutriplot_db
CREATE EXTENSION postgis;
\q

# Update .env
DATABASE_URL=postgresql://postgres:password@localhost:5432/nutriplot_db
```

**Option C: Docker**

```powershell
# docker-compose.yml
docker-compose up -d

# Database will be available at localhost:5432
```

#### Step 6: Initialize Database Tables

```powershell
# Run database initialization
python -c "from utils.database import init_db; init_db()"

# Verify tables created
python -c "from utils.database import engine; print(engine.table_names())"
```

#### Step 7: Run the API Server

```powershell
# Development mode (auto-reload enabled)
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000 --log-level info
```

#### Step 8: Verify Installation

**Access endpoints:**
- **API Base:** http://localhost:8000
- **Health Check:** http://localhost:8000/health
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Spec:** http://localhost:8000/openapi.json

**Test authentication:**
```powershell
# Register new user
curl -X POST "http://localhost:8000/api/v1/auth/register" ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"Test123!@#\",\"full_name\":\"Test User\"}"

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@example.com\",\"password\":\"Test123!@#\"}"
```

**See [API_EXAMPLES.md](./API_EXAMPLES.md) for complete API usage guide with 50+ examples.**

---

## 📁 Project Structure

```
backend/
├── main.py                      # FastAPI app entry point, middleware, routers
├── config.py                    # Environment variables, configuration settings
├── requirements.txt             # Python dependencies with pinned versions
├── start.py                     # Development server launcher
├── .env.example                # Template for environment variables
│
├── models/                      # Database Models (SQLAlchemy + GeoAlchemy2)
│   ├── __init__.py             # Model exports
│   ├── base.py                 # Base model class with common fields
│   ├── user.py                 # User entity (auth, profile)
│   ├── field.py                # Field entity (polygon boundaries, geospatial)
│   └── scan.py                 # Scan entity (point locations, ML results)
│
├── schemas/                     # Request/Response Schemas (Pydantic)
│   ├── __init__.py
│   ├── auth.py                 # Login, register, token responses
│   ├── field.py                # Field CRUD validation
│   ├── scan.py                 # Scan upload, analysis response
│   ├── prescription.py         # Prescription recommendation formats
│   └── common.py               # Shared schemas (pagination, errors)
│
├── routes/                      # API Endpoints (FastAPI Routers)
│   ├── __init__.py
│   ├── auth.py                 # POST /auth/register, /auth/login, GET /auth/me
│   ├── field.py                # CRUD for /fields
│   ├── scan.py                 # POST /scans (image upload), GET /scans
│   └── prescription.py         # GET /prescriptions/{field_id}
│
├── services/                    # Business Logic Layer
│   ├── __init__.py
│   ├── auth_service.py         # User registration/login logic
│   ├── field_service.py        # Field operations, geospatial queries
│   ├── scan_service.py         # Image processing, ML inference orchestration
│   ├── prescription_service.py # Fertilizer recommendations, cost calculation
│   ├── storage_service.py      # Supabase storage integration
│   └── ml_engine.py            # TensorFlow model inference
│
├── utils/                       # Utilities and Helpers
│   ├── __init__.py
│   ├── database.py             # SQLAlc hemy engine, session management
│   ├── supabase_client.py      # Supabase initialization
│   ├── auth_middleware.py      # JWT verification, get_current_user dependency
│   ├── validators.py           # Input validation (GeoJSON, files, etc.)
│   ├── geospatial.py           # PostGIS helpers (area calculation, distance)
│   ├── error_handlers.py       # Global exception handlers
│   ├── exceptions.py           # Custom exception classes
│   └── retry.py                # Retry logic for external services
│
├── tests/                       # Test Suite (Pytest)
│   ├── conftest.py             # Test fixtures, database setup
│   ├── test_unit.py            # 38 unit tests (validators, security)
│   ├── test_integration_simple.py  # 14 integration tests (workflows)
│   ├── test_api_standalone.py  # 24 API tests (endpoints)
│   ├── test_models.py          # Model validation tests
│   ├── test_security.py        # Security test suite
│   └── ... (other test files)
│
├── htmlcov/                     # Coverage report (HTML)
│   └── index.html              # Open in browser for visual coverage
│
├── docs/                        # Documentation
│   ├── API_EXAMPLES.md         # 66KB guide with 50+ examples
│   ├── ENVIRONMENT_VARIABLES.md # Complete config reference
│   ├── ARCHITECTURE.md         # System architecture diagrams
│   ├── TROUBLESHOOTING.md      # Common issues and solutions
│   ├── PHASE_*_GUIDE.md        # Implementation phase guides (1-15)
│   └── README.md               # (This file)
│
└── models/                      # ML Models
    └── nutrient_model.h5       # TensorFlow SavedModel (MobileNetV2)
```

### Key Components

**Entry Point (`main.py`):**
- FastAPI application instance
- Middleware (CORS, rate limiting, error handling)
- Router registration (auth, fields, scans, prescriptions)
- OpenAPI configuration (Swagger UI, ReDoc)
- Startup/shutdown events

**Configuration (`config.py`):**
- Environment variable loading (.env)
- Database connection strings
- Supabase credentials
- JWT settings
- ML model paths
- Rate limit configuration

**Database Layer (`models/`):**
- SQLAlchemy ORM models
- Geospatial fields (GEOMETRY types via GeoAlchemy2)
- Relationships (User → Fields → Scans)
- Business methods (to_dict, calculate_area, etc.)

**API Layer (`routes/`):**
- HTTP request handling
- Input validation (via Pydantic schemas)
- Response formatting
- Error handling
- Dependency injection (auth, database sessions)

**Business Logic (`services/`):**
- Core application logic
- Database operations
- External API integration (Supabase, ML)
- Stateless functions
- No HTTP awareness

**Documentation:**
- See [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- See [API_EXAMPLES.md](./API_EXAMPLES.md) for usage examples
- See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for debugging help

---

## ⚙️ Configuration

### Environment Variables

All configuration is managed through environment variables loaded from `.env` file.

**Required Variables:**
```env
# Database Connection
DATABASE_URL=postgresql://user:password@host:5432/dbname

# JWT Authentication
JWT_SECRET_KEY=your-secret-key-minimum-32-characters-long
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Supabase (Auth + Storage)
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
```

**Optional Variables:**
```env
# Application
DEBUG=True  # Set False in production
ENVIRONMENT=development  # development | staging | production

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Rate Limiting
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW=60

# File Upload
MAX_FILE_SIZE=5242880  # 5MB in bytes
ALLOWED_IMAGE_TYPES=image/jpeg,image/png

# ML Model
ML_MODEL_PATH=models/nutrient_model.h5
ML_CONFIDENCE_THRESHOLD=0.5

# Storage
SUPABASE_BUCKET_NAME=field-scans

# Logging
LOG_LEVEL=INFO  # DEBUG | INFO | WARNING | ERROR
```

**For detailed configuration guide including:**
- Security best practices
- Environment-specific settings (dev/staging/prod)
- Troubleshooting configuration issues
- Example values

**See [ENVIRONMENT_VARIABLES.md](./ENVIRONMENT_VARIABLES.md)**

### Database Configuration

**Development (Local PostgreSQL):**
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/nutriplot_dev
```

**Development (Supabase):**
```env
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT-ID].supabase.co:5432/postgres
```

**Production (SSL Required):**
```env
DATABASE_URL=postgresql://user:pass@prod-host:5432/nutriplot?sslmode=require
```

**Enable PostGIS:**
```sql
-- Run once in your database
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Verify installation
SELECT PostGIS_Version();
```

**Initialize Tables:**
```powershell
# Create all tables
python -c "from utils.database import init_db; init_db()"

# Or using Python REPL
python
>>> from utils.database import Base, engine
>>> Base.metadata.create_all(bind=engine)
>>> exit()
```

### Supabase Setup

1. **Create Project:** https://supabase.com/dashboard

2. **Get credentials:**
   - Project URL: Settings → API → Project URL
   - Anon Key: Settings → API → anon/public key
   - Service Role Key: Settings → API → service_role key (keep secret!)

3. **Create Storage Bucket:**
   - Storage → Create Bucket
   - Name: `field-scans`
   - Public: Yes (or configure signed URLs)

4. **Set Bucket Policies:**
   ```sql
   -- Allow authenticated users to upload
   CREATE POLICY "Allow authenticated uploads"
   ON storage.objects FOR INSERT
   TO authenticated
   WITH CHECK (bucket_id = 'field-scans');
   
   -- Allow public read
   CREATE POLICY "Allow public read"
   ON storage.objects FOR SELECT
   TO public
   USING (bucket_id = 'field-scans');
   ```

5. **Configure Google OAuth (Optional):**
   - Authentication → Providers → Google
   - Add Google Client ID/Secret
   - Add authorized redirect URI

### File Upload Configuration

**Adjust upload limits:**
```python
# config.py
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
```

**Supported formats:**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp) - if enabled

**Image validation:**
- Magic number checking (not just extension)
- Size limits enforced
- Automatic thumbnail generation (300x300px)

### ML Model Configuration

**Model Location:**
```env
ML_MODEL_PATH=models/nutrient_model.h5
```

**Model Input:**
- Size: 224x224 pixels
- Channels: RGB (3)
- Normalization: [0, 1] range

**Confidence Threshold:**
```env
ML_CONFIDENCE_THRESHOLD=0.5  # 50%
```

Lower threshold = more detections (but less accurate)  
Higher threshold = fewer detections (but more confident)

### Logging Configuration

**Set log level:**
```env
LOG_LEVEL=INFO  # DEBUG for development, WARNING for production
```

**Log to file:**
```python
# config.py
import logging

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api.log'),
        logging.StreamHandler()
    ]
)
```

## 🧪 Testing

### Phase 14: Comprehensive Testing Suite ✅

**Total Tests:** 76 tests (all passing)

```bash
# Run all test suites
pytest test_unit.py test_integration_simple.py test_api_standalone.py -v

# Run specific test suite
pytest test_unit.py -v                    # Unit tests (38 tests)
pytest test_integration_simple.py -v      # Integration tests (14 tests)
pytest test_api_standalone.py -v          # API tests (24 tests)

# Run with coverage report
pytest test_unit.py test_integration_simple.py test_api_standalone.py \
  --cov=utils --cov=models --cov=schemas \
  --cov-report=term --cov-report=html
```

### Test Coverage:
- **Unit Tests:** 38 tests - Input validation, security, geospatial
- **Integration Tests:** 14 tests - Complete workflows
- **API Tests:** 24 tests - API patterns and structures
- **Security Tests:** 29 tests - XSS, SQL injection, rate limiting
- **Coverage:** 69% on validators, 77% on exceptions

See [PHASE_14_GUIDE.md](PHASE_14_GUIDE.md) for detailed testing documentation.

---

## 📚 API Documentation

### Interactive Documentation

**Swagger UI (Recommended):** http://localhost:8000/docs  
- Try endpoints interactively
- See request/response schemas
- Built-in auth support

**ReDoc:** http://localhost:8000/redoc  
- Beautiful documentation
- Searchable
- Better for reading

**OpenAPI Spec:** http://localhost:8000/openapi.json  
- JSON schema
- Import into Postman/Insomnia
- Generate client SDKs

### API Endpoints Overview

#### 🔐 Authentication (`/api/v1/auth`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/auth/register` | Register new user | ❌ |
| `POST` | `/auth/login` | Login with email/password | ❌ |
| `POST` | `/auth/google` | Google OAuth login | ❌ |
| `GET` | `/auth/me` | Get current user profile | ✅ |
| `POST` | `/auth/refresh` | Refresh access token | ✅ |

#### 🌾 Field Management (`/api/v1/fields`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/fields` | Create new field | ✅ |
| `GET` | `/fields` | List user's fields (paginated) | ✅ |
| `GET` | `/fields/{id}` | Get field by ID | ✅ |
| `PATCH` | `/fields/{id}` | Update field (name, crop, soil) | ✅ |
| `DELETE` | `/fields/{id}` | Soft delete field | ✅ |
| `GET` | `/fields/nearby` | Find fields within radius | ✅ |

#### 📷 Scan & Analysis (`/api/v1/scans`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/scans` | Upload leaf image for ML analysis | ✅ |
| `GET` | `/scans` | List scans (filterable by field) | ✅ |
| `GET` | `/scans/{id}` | Get scan details with ML results | ✅ |
| `DELETE` | `/scans/{id}` | Delete scan and image | ✅ |
| `GET` | `/scans/field/{field_id}` | Get all scans for a field | ✅ |

#### 💊 Prescriptions (`/api/v1/prescriptions`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/prescriptions/{field_id}` | Generate fertilizer prescription | ✅ |

#### ❤️ Health & Monitoring

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/health` | API health check | ❌ |
| `GET` | `/` | API info (version, name, docs) | ❌ |

### Request/Response Examples

#### Create Field

**Request:**
```http
POST /api/v1/fields HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
Content-Type: application/json

{
  "name": "North Field",
  "crop_type": "wheat",
  "soil_type": "loam",
  "boundary": {
    "type": "Polygon",
    "coordinates": [
      [
        [-122.4194, 37.7749],
        [-122.4180, 37.7749],
        [-122.4180, 37.7735],
        [-122.4194, 37.7735],
        [-122.4194, 37.7749]
      ]
    ]
  }
}
```

**Response:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "North Field",
  "crop_type": "wheat",
  "soil_type": "loam",
  "boundary": {...},
  "area_acres": 5.23,
  "area_hectares": 2.12,
  "scan_count": 0,
  "created_at": "2026-02-12T10:30:00Z",
  "updated_at": "2026-02-12T10:30:00Z"
}
```

#### Upload Scan

**Request:**
```http
POST /api/v1/scans HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="field_id"

123e4567-e89b-12d3-a456-426614174000
------WebKitFormBoundary
Content-Disposition: form-data; name="latitude"

37.7749
------WebKitFormBoundary
Content-Disposition: form-data; name="longitude"

-122.4194
------WebKitFormBoundary
Content-Disposition: form-data; name="image"; filename="leaf.jpg"
Content-Type: image/jpeg

[binary image data]
------WebKitFormBoundary--
```

**Response:**
```json
{
  "id": "789e4567-e89b-12d3-a456-426614174111",
  "field_id": "123e4567-e89b-12d3-a456-426614174000",
  "image_url": "https://xxx.supabase.co/storage/v1/object/public/scans/789.jpg",
  "thumbnail_url": "https://xxx.supabase.co/storage/v1/object/public/scans/789_thumb.jpg",
  "deficiency_detected": "Nitrogen Deficiency",
  "confidence_score": 0.92,
  "severity": "moderate",
  "model_version": "v1.0.0",
  "processing_time_ms": 234,
  "location": {
    "type": "Point",
    "coordinates": [-122.4194, 37.7749]
  },
  "created_at": "2026-02-12T11:15:00Z"
}
```

**For complete examples including:**
- All authentication flows
- Error handling
- Pagination
- Spatial queries
- Python/JavaScript code samples
- curl examples

**See [API_EXAMPLES.md](./API_EXAMPLES.md) - 66KB comprehensive guide with 50+ examples**

### Rate Limiting

API endpoints are rate-limited to prevent abuse:

- **Auth endpoints:** 5 requests/min per IP
- **Field/Scan read:** 100 requests/min per user
- **Scan upload:** 10 requests/min per user
- **Prescription:** 20 requests/min per user

**Response when limit exceeded:**
```json
{
  "detail": "Rate limit exceeded. Try again in 42 seconds."
}
```

### Authentication

All protected endpoints require JWT token in header:

```http
Authorization: Bearer <your-jwt-token>
```

**Token lifetime:** 60 minutes (configurable)  
**Token refresh:** Use `/auth/refresh` endpoint before expiry

### Error Response Format

All errors follow consistent format:

```json
{
  "detail": "Error message describing what went wrong",
  "error_code": "FIELD_NOT_FOUND",
  "timestamp": "2026-02-12T12:00:00Z"
}
```

**Common Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (missing/invalid token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `429` - Rate Limit Exceeded
- `500` - Internal Server Error

---

## 🏗️ Development

### Development Workflow

#### 1. Create Feature Branch
```powershell
git checkout -b feature/add-soil-analysis
```

#### 2. Set Up Development Environment
```powershell
# Ensure virtual environment is active
.\venv\Scripts\Activate.ps1

# Install dev dependencies
pip install pytest black pylint pytest-cov
```

#### 3. Write Code

**Adding New API Endpoint:**

```python
# Step 1: Define Pydantic schema (schemas/soil.py)
from pydantic import BaseModel, Field

class SoilAnalysisCreate(BaseModel):
    field_id: str = Field(..., description="Field UUID")
    ph_level: float = Field(..., ge=0, le=14)
    nitrogen_ppm: float = Field(..., ge=0)
    # ... other fields

class SoilAnalysisResponse(SoilAnalysisCreate):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True
```

```python
# Step 2: Create database model (models/soil.py)
from sqlalchemy import Column, String, Float, ForeignKey
from models.base import BaseModel

class SoilAnalysis(BaseModel):
    __tablename__ = "soil_analyses"
    
    field_id = Column(String, ForeignKey("fields.id"))
    ph_level = Column(Float, nullable=False)
    nitrogen_ppm = Column(Float)
    # ... other columns
```

```python
# Step 3: Implement service (services/soil_service.py)
from models.soil import SoilAnalysis
from schemas.soil import SoilAnalysisCreate

class SoilService:
    @staticmethod
    def create_analysis(db, data: SoilAnalysisCreate, user_id: str):
        # Verify field ownership
        # Business logic here
        analysis = SoilAnalysis(**data.dict(), user_id=user_id)
        db.add(analysis)
        db.commit()
        return analysis
```

```python
# Step 4: Add route (routes/soil.py)
from fastapi import APIRouter, Depends
from services.soil_service import SoilService
from schemas.soil import SoilAnalysisCreate, SoilAnalysisResponse

router = APIRouter(prefix="/soil", tags=["soil"])

@router.post("", response_model=SoilAnalysisResponse, status_code=201)
async def create_soil_analysis(
    data: SoilAnalysisCreate,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    return SoilService.create_analysis(db, data, current_user.id)
```

```python
# Step 5: Register router (main.py)
from routes import soil

app.include_router(soil.router, prefix="/api/v1")
```

#### 4. Write Tests

```python
# tests/test_soil.py
import pytest
from fastapi.testclient import TestClient

def test_create_soil_analysis(client: TestClient, auth_headers):
    response = client.post(
        "/api/v1/soil",
        json={
            "field_id": "uuid-here",
            "ph_level": 6.5,
            "nitrogen_ppm": 25.0
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    assert response.json()["ph_level"] == 6.5
```

#### 5. Run Tests
```powershell
# Run all tests
pytest -v

# Run specific test file
pytest tests/test_soil.py -v

# Run with coverage
pytest --cov=services --cov-report=html
```

#### 6. Format and Lint
```powershell
# Format code (auto-fixes)
black .

# Lint code (check issues)
pylint services/soil_service.py routes/soil.py

# Fix imports
isort .
```

#### 7. Commit Changes
```powershell
git add .
git commit -m "feat: add soil analysis endpoints"
git push origin feature/add-soil-analysis
```

### Code Style Guidelines

**Follow PEP 8:**
- 4 spaces for indentation
- Max line length: 88 characters (Black default)
- descriptive_variable_names (snake_case)
- ClassNames (PascalCase)

**Docstrings:**
```python
def calculate_fertilizer_rate(field_area: float, deficiency: str) -> float:
    """
    Calculate fertilizer application rate based on field area and deficiency.
    
    Args:
        field_area: Field size in acres
        deficiency: Detected nutrient deficiency (e.g., "Nitrogen")
        
    Returns:
        Recommended fertilizer rate in lbs/acre
        
    Raises:
        ValueError: If field_area is negative or deficiency unknown
    """
    if field_area < 0:
        raise ValueError("Field area must be positive")
    # Implementation...
```

**Type Hints:**
```python
from typing import List, Optional, Dict

def get_recent_scans(
    field_id: str,
    limit: int = 10,
    offset: int = 0
) -> List[Scan]:
    ...
```

### Debugging

**Using Python Debugger:**
```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use VS Code debugger (launch.json)
{
  "name": "FastAPI",
  "type": "python",
  "request": "launch",
  "module": "uvicorn",
  "args": ["main:app", "--reload"],
  "jinja": true
}
```

**Logging:**
```python
import logging

logger = logging.getLogger(__name__)

# In service functions
logger.info(f"Processing scan {scan_id}")
logger.error(f"Failed to upload image: {error}")
```

**Enable Debug Mode:**
```env
# .env
LOG_LEVEL=DEBUG
```

### Database Migrations (Future)

Currently using SQLAlchemy create_all(). For production, use Alembic:

```powershell
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Add soil_analyses table"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 🚀 Deployment

### Pre-Deployment Checklist

- [ ] All tests passing (`pytest`)
- [ ] Coverage > 70% (`pytest --cov`)
- [ ] No linting errors (`pylint`, `black --check`)
- [ ] Environment variables documented
- [ ] Database migrations tested
- [ ] API documentation up-to-date
- [ ] Security review complete
- [ ] Performance tested (load testing)

### Production Configuration

**environment variables (.env or platform config):**
```env
# Set production mode
DEBUG=False
ENVIRONMENT=production

# Strong JWT secret (32+ characters)
JWT_SECRET_KEY=<generated-with-openssl-rand-hex-32>

# Production database
DATABASE_URL=postgresql://user:pass@prod-db.example.com:5432/nutriplot

# Production CORS
CORS_ORIGINS=https://nutriplot.com,https://app.nutriplot.com

# Increase rate limits for production load
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Sentry for error tracking (optional)
SENTRY_DSN=https://your-sentry-dsn

# Log level
LOG_LEVEL=WARNING
```

### Deployment Options

#### Option 1: Cloud Platform (Render, Railway, Fly.io)

**Render (Recommended for beginners):**

1. Create `render.yaml`:
```yaml
services:
  - type: web
    name: nutriplot-api
    env: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT"
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: nutriplot-db
          property: connectionString
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: PYTHON_VERSION
        value: 3.11.0

databases:
  - name: nutriplot-db
    databaseName: nutriplot
    user: nutriplot_user
    plan: starter  # Free tier
```

2. Push to GitHub
3. Connect repository in Render dashboard
4. Deploy

**Railway:**
```powershell
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

#### Option 2: Docker Container

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

# Install PostGIS client libraries
RUN apt-get update && apt-get install -y \
    libpq-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run with gunicorn
CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/nutriplot
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_KEY=${SUPABASE_KEY}
    depends_on:
      - db
  
  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_DB=nutriplot
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

**Build and run:**
```powershell
docker-compose up --build
```

#### Option 3: Traditional Server (Ubuntu/Debian)

**Install dependencies:**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install PostgreSQL + PostGIS
sudo apt install postgresql-15 postgresql-15-postgis-3 -y

# Install Nginx (reverse proxy)
sudo apt install nginx -y

# Install Supervisor (process manager)
sudo apt install supervisor -y
```

**Set up application:**
```bash
# Clone repository
cd /var/www
sudo git clone https://github.com/your-org/nutriplot-ai.git
cd nutriplot-ai/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

**Configure Supervisor:**
```ini
# /etc/supervisor/conf.d/nutriplot.conf
[program:nutriplot]
directory=/var/www/nutriplot-ai/backend
command=/var/www/nutriplot-ai/backend/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 127.0.0.1:8000
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/nutriplot/err.log
stdout_logfile=/var/log/nutriplot/out.log
environment=DATABASE_URL="postgresql://...",JWT_SECRET_KEY="..."
```

**Configure Nginx:**
```nginx
# /etc/nginx/sites-available/nutriplot
server {
    listen 80;
    server_name api.nutriplot.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Start services:**
```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/nutriplot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Start application
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start nutriplot
```

### Performance Optimization

**Gunicorn Workers:**
```powershell
# Formula: (2 * CPU_CORES) + 1
# For 2 CPU cores: 5 workers
gunicorn main:app -w 5 -k uvicorn.workers.UvicornWorker
```

**Database Connection Pooling:**
```python
# config.py
SQLALCHEMY_POOL_SIZE = 10
SQLALCHEMY_MAX_OVERFLOW = 20
```

**Enable Compression:**
```python
# main.py
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### Monitoring

**Health Check Endpoint:**
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": "connected" if check_db() else "disconnected"
    }
```

**Error Tracking (Sentry):**
```powershell
pip install sentry-sdk
```

```python
# main.py
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    environment="production",
    traces_sample_rate=0.1
)
```

**Logging:**
```python
# config.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

###SSL/TLS (HTTPS)

**Using Certbot (Let's Encrypt):**
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d api.nutriplot.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

---

## 🐛 Troubleshooting

### Quick Diagnostics

**Check API Health:**
```powershell
curl http://localhost:8000/health
```

**Verify Database Connection:**
```powershell
python -c "from utils.database import engine; print(engine.connect())"
```

**Test Authentication:**
```powershell
# Register user
curl -X POST http://localhost:8000/api/v1/auth/register ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"test@test.com\",\"password\":\"Test123!\"}"
```

### Common Issues

**❌ Import errors after installing packages**  
→ Ensure virtual environment is activated  
→ Run `pip list` to verify installations

**❌ Database connection errors**  
→ Check PostgreSQL is running  
→ Verify `DATABASE_URL` in `.env`  
→ Ensure PostGIS extension enabled: `CREATE EXTENSION postgis;`

**❌ CORS errors from frontend**  
→ Add frontend URL to `CORS_ORIGINS` in `.env`  
→ Restart backend after `.env` changes

**❌ TensorFlow installation fails**  
→ Try `tensorflow==2.19.0` or `tensorflow-cpu`  
→ Ensure Python 3.11 or 3.12 (not 3.13+)

**❌ 401 Unauthorized errors**  
→ Check `Authorization: Bearer <token>` header format  
→ Verify token not expired (60 min default)  
→ Confirm `SUPABASE_URL` and `SUPABASE_KEY` correct

**❌ File upload fails (413 Payload Too Large)**  
→ Increase `MAX_FILE_SIZE` in `config.py`  
→ Default limit: 5MB

**❌ ML prediction returns low confidence**  
→ Use high-quality images (min 800x600)  
→ Ensure good lighting and clear leaf view  
→ Lower `ML_CONFIDENCE_THRESHOLD` in config

### Advanced Debugging

**Enable debug logging:**
```env
# .env
LOG_LEVEL=DEBUG
```

**Run tests to diagnose:**
```powershell
# All tests
pytest -v

# Specific area
pytest tests/test_api_standalone.py -v
pytest tests/test_security.py -v
```

**Check database tables:**
```sql
-- Connect to database
psql DATABASE_URL

-- List tables
\dt

-- Check PostGIS
SELECT PostGIS_Version();

-- View data
SELECT * FROM users LIMIT 5;
SELECT id, ST_AsText(boundary) FROM fields LIMIT 5;
```

**For detailed troubleshooting guides:**

📖 **[TROUBLESHOOTING.md](./TROUBLESHOOTING.md)** - Comprehensive guide with:
- Installation issues (TensorFlow, PostGIS, Python versions)
- Database issues (connections, migrations, geospatial queries)
- Authentication issues (token verification, OAuth)
- API issues (validation errors, rate limits, CORS)
- ML model issues (predictions, confidence scores)
- File upload issues
- Performance optimization
- Deployment issues
- And much more...

---

## 📖 Additional Documentation

- **[API_EXAMPLES.md](./API_EXAMPLES.md)** - 66KB guide with 50+ code examples (curl, Python, JavaScript)
- **[ENVIRONMENT_VARIABLES.md](./ENVIRONMENT_VARIABLES.md)** - Complete configuration reference with security best practices
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - System architecture, data flow, component diagrams
- **[TROUBLESHOOTING.md](./TROUBLESHOOTING.md)** - Common issues and solutions
- **[PHASE_*_GUIDE.md](./PHASE_14_GUIDE.md)** - Implementation phase guides (Phases 1-15)

---

## 🤝 Contributing

### How to Contribute

1. **Fork the repository**
2. **Create feature branch:** `git checkout -b feature/amazing-feature`
3. **Make changes and add tests**
4. **Run tests:** `pytest -v`
5. **Format code:** `black . && isort .`
6. **Commit:** `git commit -m 'feat: add amazing feature'`
7. **Push:** `git push origin feature/amazing-feature`
8. **Create Pull Request**

### Contribution Guidelines

- All new features must include tests
- Maintain test coverage above 70%
- Follow PEP 8 style guide
- Add docstrings to all functions
- Update documentation as needed
- Keep commits atomic and well-described

---

## 👥 Team

- **Backend Developer:** Person 1 - API, business logic, ML integration
- **Database Team:** Person 2 - Schema design, PostgreSQL, PostGIS
- **Frontend Team:** Person 3 - React app, user interface

---

## 📄 License

This project is part of the NutriPlot AI platform.  
**All rights reserved © 2026 NutriPlot AI Team**

For licensing inquiries, contact the project maintainers.

---

## 📞 Support & Contact

**Need Help?**

1. **Check Documentation:**
   - Start with this README
   - Review [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
   - See [API_EXAMPLES.md](./API_EXAMPLES.md) for usage examples

2. **Test Your Setup:**
   - Run `pytest -v` to verify environment
   - Check `/health` endpoint
   - Review logs in console

3. **Contact Team:**
   - Backend Lead: Person 1
   - Database Team: Person 2
   - Frontend Team: Person 3

**Found a Bug?**
- Create an issue with reproduction steps
- Include error messages and logs
- Mention Python version, OS, and dependencies

**Security Issues?**
- **DO NOT** create public issues for security vulnerabilities
- Contact backend team directly
- Include detailed description of the issue

---

## 🗺️ Roadmap

### Completed ✅ **ALL 18 PHASES DONE!**
- [x] Phase 1-4: Core API (auth, fields, scans, prescriptions)
- [x] Phase 5: Geospatial features (PostGIS integration)
- [x] Phase 6-7: Storage and ML integration
- [x] Phase 8-13: Security, validation, error handling
- [x] Phase 14: Comprehensive testing (76 tests)
- [x] Phase 15: Documentation (API, architecture, guides)
- [x] **Phase 16: Logging & Monitoring** (JSON logging, Sentry, metrics) ⭐ **Feb 15, 2026**
- [x] Phase 17: Deployment Preparation (migrations, Docker, configs)
- [x] Phase 18: Performance Optimization (caching, compression, pooling)

**🎉 Backend Development Complete - Production Ready!**

### Future Enhancements 🔮
- [ ] Redis caching layer for distributed systems
- [ ] WebSocket support for real-time updates
- [ ] Batch image processing queue
- [ ] Advanced ML models (disease detection, multiple crops)
- [ ] Mobile app API optimization
- [ ] GraphQL endpoint alternative
- [ ] Internationalization (i18n)
- [ ] Analytics dashboard
- [ ] Automated backup system

---

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **PostGIS** - Geospatial database extension
- **Supabase** - Authentication and storage
- **TensorFlow** - Machine learning framework
- **PostgreSQL** - Reliable database system

---

**Last Updated:** February 15, 2026  
**Version:** 1.0.0 (Production Ready)  
**API Version:** v1  
**Status:** ✅ All 18 Backend Phases Complete

---

Made with ❤️ by the NutriPlot AI Team

