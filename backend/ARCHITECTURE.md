# NutriPlot AI - System Architecture

**Backend API Architecture Documentation**

---

## Table of Contents

- [System Overview](#system-overview)
- [Architecture Diagram](#architecture-diagram)
- [Technology Stack](#technology-stack)
- [Component Architecture](#component-architecture)
- [Data Flow](#data-flow)
- [Database Schema](#database-schema)
- [API Design](#api-design)
- [Security Architecture](#security-architecture)
- [Deployment Architecture](#deployment-architecture)

---

## System Overview

NutriPlot AI is a three-tier web application following **RESTful API** principles with strict separation of concerns:

```
┌─────────────────┐
│   Frontend      │  React/Vite (Person 3)
│   (Web App)     │  - User Interface
└────────┬────────┘  - State Management
         │           - API Integration
         │ HTTPS/REST
         ▼
┌─────────────────┐
│   Backend API   │  FastAPI/Python (Person 1)
│   (This Repo)   │  - Business Logic
└────────┬────────┘  - Authentication
         │           - ML Inference
         │ SQL/PostGIS
         ▼
┌─────────────────┐
│   Database      │  PostgreSQL+PostGIS (Person 2)
│   (Supabase)    │  - Data Storage
└─────────────────┘  - Geospatial Queries
```

---

## Architecture Diagram

### High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                          │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐         │
│  │  Web App    │  │ Mobile App  │  │  Admin Panel │         │
│  │ (React)     │  │  (Future)   │  │   (Future)   │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬───────┘         │
└─────────┼─────────────────┼─────────────────┼────────────────┘
          │                 │                 │
          └─────────────────┴─────────────────┘
                            │
                     HTTPS/REST/JSON
                            │
┌──────────────────────────┼────────────────────────────────────┐
│                    APPLICATION LAYER                           │
│              ┌──────────────────────────┐                      │
│              │      FastAPI App         │                      │
│              │    ┌──────────────┐      │                      │
│              │    │   Routes     │      │                      │
│              │    │  (Endpoints) │      │                      │
│              │    └──────┬───────┘      │                      │
│              │           │              │                      │
│              │    ┌──────▼───────┐      │                      │
│              │    │   Services   │      │                      │
│              │    │(Business Logic)     │                      │
│              │    └──────┬───────┘      │                      │
│              │           │              │                      │
│          ┌───┴───────────┴───────────┬──┴───┐                 │
│          │                           │      │                 │
│  ┌───────▼────────┐  ┌───────▼──────▼──┐  ┌▼──────────┐      │
│  │  ML Engine     │  │  Auth Middleware│  │  Validators│      │
│  │ (TensorFlow)   │  │  (Supabase JWT) │  │  (Pydantic)│      │
│  └────────────────┘  └─────────────────┘  └────────────┘      │
└────────────────────────────┬────────────────────────────────┘
                             │
        ┌────────────────────┴────────────────────┐
        │                                         │
    SQLAlchemy                               Supabase
    (ORM+PostGIS)                           Storage API
        │                                         │
┌───────▼──────────────────────────┐  ┌──────────▼──────────┐
│      DATA LAYER                  │  │   STORAGE LAYER      │
│  ┌─────────────────────────┐     │  │  ┌───────────────┐  │
│  │ PostgreSQL + PostGIS    │     │  │  │ Object Storage│  │
│  │ ┌─────────────────────┐ │     │  │  │   (Images)    │  │
│  │ │  users              │ │     │  │  │ ─ Scans       │  │
│  │ │  fields (POLYGON)   │ │     │  │  │ ─ Thumbnails  │  │
│  │ │  scans (POINT)      │ │     │  │  └───────────────┘  │
│  │ └─────────────────────┘ │     │  │                      │
│  └─────────────────────────┘     │  └──────────────────────┘
└──────────────────────────────────┘
```

---

## Technology Stack

### Application Layer

#### Web Framework
- **FastAPI** 0.115.0
  - Automatic OpenAPI documentation
  - Pydantic data validation
  - Dependency injection
  - Async support

#### Server
- **Uvicorn** 0.32.0
  - ASGI server
  - Hot reload in development
  - Multi-worker support in production

### Data Layer

#### Database
- **PostgreSQL** 15+
  - ACID compliance
  - JSON support
  - Full-text search
  
- **PostGIS** 3.3+
  - Geospatial types (GEOMETRY, GEOGRAPHY)
  - Spatial indexes (GIST)
  - Spatial functions (ST_Area, ST_Contains, ST_DWithin)

#### ORM
- **SQLAlchemy** 2.0.36
  - Declarative models
  - Query builder
  - Connection pooling
  
- **GeoAlchemy2** 0.15.2
  - Geospatial type mapping
  - Spatial query support

### Authentication & Storage

- **Supabase** 2.9.0
  - Authentication (JWT)
  - Storage (images)
  - Database hosting
  
- **GoTrue** 2.9.1
  - User management
  - OAuth providers (Google)

### Machine Learning

- **TensorFlow** 2.20.0
  - Model inference
  - MobileNetV2 architecture
  
- **NumPy** 1.26.4
  - Array operations
  
- **Pillow** 11.0.0
  - Image preprocessing
  - Thumbnail generation

---

## Component Architecture

### Layered Architecture

```
┌──────────────────────────────────────┐
│         PRESENTATION LAYER           │
│  ┌────────────────────────────────┐  │
│  │  Routes (API Endpoints)        │  │
│  │  - Request validation          │  │
│  │  - Response serialization      │  │
│  │  - Error handling              │  │
│  └────────────────────────────────┘  │
└──────────────────┬───────────────────┘
                   │
┌──────────────────▼───────────────────┐
│        BUSINESS LOGIC LAYER          │
│  ┌────────────────────────────────┐  │
│  │  Services                      │  │
│  │  - Field management            │  │
│  │  - Scan processing             │  │
│  │  - Prescription calculation    │  │
│  │  - ML inference                │  │
│  └────────────────────────────────┘  │
└──────────────────┬───────────────────┘
                   │
┌──────────────────▼───────────────────┐
│         DATA ACCESS LAYER            │
│  ┌────────────────────────────────┐  │
│  │  Models (SQLAlchemy)           │  │
│  │  - Database operations         │  │
│  │  - Relationships               │  │
│  │  - Business methods            │  │
│  └────────────────────────────────┘  │
└──────────────────┬───────────────────┘
                   │
┌──────────────────▼───────────────────┐
│           DATABASE LAYER             │
│              PostgreSQL + PostGIS    │
└──────────────────────────────────────┘
```

### Module Structure

#### Routes Module
**Responsibility:** HTTP request handling

```python
routes/
├── auth.py          # Authentication endpoints
├── field.py         # Field CRUD
├── scan.py          # Image upload & analysis
└── prescription.py  # Fertilizer recommendations
```

**Pattern:**
1. Receive HTTP request
2. Validate input (Pydantic schemas)
3. Call service layer
4. Format response
5. Handle errors

#### Services Module
**Responsibility:** Business logic

```python
services/
├── auth_service.py        # User authentication
├── field_service.py       # Field operations
├── scan_service.py        # Scan processing
├── prescription_service.py# Prescription logic
├── storage_service.py     # Image storage
└── ml_engine.py           # ML inference
```

**Pattern:**
1. Receive validated data
2. Execute business logic
3. Interact with database/external services
4. Return domain objects
5. No HTTP awareness

#### Models Module
**Responsibility:** Data persistence

```python
models/
├── base.py    # Base model class
├── user.py    # User entity
├── field.py   # Field entity (geospatial)
└── scan.py    # Scan entity (geospatial)
```

**Pattern:**
1. Define database schema
2. Relationships
3. Business methods (to_dict, etc.)
4. No business logic

#### Utils Module
**Responsibility:** Cross-cutting concerns

```python
utils/
├── database.py          # DB connection
├── supabase_client.py   # Supabase client
├── auth_middleware.py   # JWT verification
├── validators.py        # Input validation
├── geospatial.py        # PostGIS helpers
├── error_handlers.py    # Exception handling
├── exceptions.py        # Custom exceptions
└── retry.py             # Retry logic
```

---

## Data Flow

### Request Flow Example: Create Scan

```
1. CLIENT REQUEST
   POST /api/v1/scans
   Headers: Authorization: Bearer <token>
   Body: multipart/form-data
     - field_id: uuid
     - image: file
     - latitude: float
     - longitude: float
   
   │
   ▼

2. MIDDLEWARE LAYER
   ┌─────────────────────────┐
   │ Rate Limiter            │ Check request limit
   │ (10 requests/min)       │
   └───────────┬─────────────┘
               │
   ┌───────────▼─────────────┐
   │ CORS Middleware         │ Validate origin
   └───────────┬─────────────┘
               │
   ▼

3. ROUTE HANDLER (routes/scan.py)
   ┌─────────────────────────────────┐
   │ @router.post("")                │
   │ async def create_scan(...)      │
   │   - Parse multipart data        │
   │   - Validate file type/size     │
   │   - Get current user (JWT)      │
   └────────────┬────────────────────┘
                │
                ▼

4. SERVICE LAYER (services/scan_service.py)
   ┌─────────────────────────────────┐
   │ ScanService.create_scan()       │
   │   ├─ Verify field ownership     │
   │   ├─ Upload image to Supabase   │
   │   ├─ Generate thumbnail         │
   │   ├─ Run ML inference           │
   │   ├─ Calculate severity         │
   │   └─ Save to database           │
   └────────────┬────────────────────┘
                │
      ┌─────────┴──────────┬──────────┐
      │                    │          │
      ▼                    ▼          ▼
   
5. EXTERNAL SERVICES / DATA LAYER
   
   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
   │  Supabase    │  │  ML Engine   │  │  PostgreSQL  │
   │  Storage     │  │ (TensorFlow) │  │  + PostGIS   │
   │              │  │              │  │              │
   │ upload_image │  │ predict()    │  │ INSERT scan  │
   │ get_url()    │  │ confidence   │  │ UPDATE stats │
   └──────────────┘  └──────────────┘  └──────────────┘
   
   │
   ▼

6. RESPONSE FORMATION
   ┌─────────────────────────────────┐
   │ ScanResponse Schema             │
   │   - id, field_id, user_id       │
   │   - image_url, thumbnail_url    │
   │   - deficiency_detected         │
   │   - confidence_score            │
   │   - severity                    │
   │   - processing_time_ms          │
   └────────────┬────────────────────┘
                │
                ▼

7. CLIENT RESPONSE
   Status: 201 Created
   Content-Type: application/json
   Body: {
     "id": "uuid",
     "deficiency_detected": "Nitrogen Deficiency",
     "confidence_score": 0.92,
     "severity": "moderate",
     ...
   }
```

---

## Database Schema

### Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                          users                               │
│─────────────────────────────────────────────────────────────│
│ • id (UUID, PK)                                             │
│ • email (VARCHAR, UNIQUE)                                   │
│ • hashed_password (VARCHAR)                                 │
│ • full_name (VARCHAR)                                       │
│ • avatar_url (VARCHAR)                                      │
│ • created_at (TIMESTAMP)                                    │
│ • updated_at (TIMESTAMP)                                    │
└────────────────┬────────────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
        │ 1               │ 1
        │                 │
        ▼                 ▼
┌──────────────────┐  ┌──────────────────────────────────┐
│     fields       │  │           scans                   │
│──────────────────│  │───────────────────────────────────│
│ • id (UUID, PK)  │  │ • id (UUID, PK)                   │
│ • user_id (FK)   │  │ • user_id (FK)                    │
│ • name (VARCHAR) │  │ • field_id (FK)                   │
│ • crop_type      │  │ • image_url (VARCHAR)             │
│ • soil_type      │  │ • thumbnail_url (VARCHAR)         │
│ • boundary       │  │ • location (GEOMETRY POINT)       │
│   (GEOMETRY      │  │ • predicted_deficiency (VARCHAR)  │
│    POLYGON)      │  │ • confidence_score (FLOAT)        │
│ • area_acres     │  │ • severity (VARCHAR)              │
│ • area_hectares  │  │ • model_version (VARCHAR)         │
│ • created_at     │  │ • processing_time_ms (INT)        │
│ • updated_at     │  │ • created_at (TIMESTAMP)          │
│ • deleted_at     │  │ • deleted_at (TIMESTAMP)          │
└────────┬─────────┘  └───────────────────────────────────┘
         │                            ▲
         │ 1                          │
         │                            │ N
         └────────────────────────────┘
              fields.scans
```

### Indexes

```sql
-- Performance indexes
CREATE INDEX idx_fields_user_id ON fields(user_id);
CREATE INDEX idx_fields_deleted_at ON fields(deleted_at);
CREATE INDEX idx_scans_user_id ON scans(user_id);
CREATE INDEX idx_scans_field_id ON scans(field_id);
CREATE INDEX idx_scans_created_at ON scans(created_at DESC);

-- Geospatial indexes (GIST)
CREATE INDEX idx_fields_boundary_gist ON fields USING GIST(boundary);
CREATE INDEX idx_scans_location_gist ON scans USING GIST(location);
```

---

## API Design

### RESTful Principles

**Resource-Oriented URLs:**
- `/api/v1/fields` - Collection
- `/api/v1/fields/{id}` - Individual resource

**HTTP Methods:**
- `GET` - Retrieve
- `POST` - Create
- `PATCH` - Partial update
- `DELETE` - Soft delete

**Status Codes:**
- `200` - OK (success)
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (authentication required)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `429` - Too Many Requests (rate limit)
- `500` - Internal Server Error

### API Versioning

**URL-based versioning:** `/api/v1/...`

Benefits:
- Clear and explicit
- Easy to maintain multiple versions
- Simple for clients to understand

### Pagination

**Query Parameters:**
```
GET /api/v1/fields?page=1&page_size=10
```

**Response Format:**
```json
{
  "total": 100,
  "page": 1,
  "page_size": 10,
  "fields": [...]
}
```

---

## Security Architecture

### Authentication Flow

```
1. USER REGISTRATION/LOGIN
   POST /api/v1/auth/register
   POST /api/v1/auth/login
   
   │
   ▼
   
2. SUPABASE AUTH
   ┌────────────────────────┐
   │ Create user            │
   │ Hash password (bcrypt) │
   │ Generate JWT token     │
   └───────────┬────────────┘
               │
               ▼
               
3. JWT TOKEN RETURNED
   {
     "access_token": "eyJ...",
     "refresh_token": "...",
     "expires_in": 3600,
     "user": {...}
   }
   
   │
   ▼
   
4. SUBSEQUENT REQUESTS
   GET /api/v1/fields
   Header: Authorization: Bearer eyJ...
   
   │
   ▼
   
5. AUTH MIDDLEWARE
   ┌────────────────────────┐
   │ Extract token          │
   │ Verify signature       │
   │ Check expiration       │
   │ Get user from Supabase │
   └───────────┬────────────┘
               │
               ▼
               
6. AUTHORIZED REQUEST
   User object available in endpoint
```

### Security Layers

1. **TLS/HTTPS** - Encrypted transport
2. **CORS** - Origin validation
3. **JWT** - Stateless authentication
4. **Rate Limiting** - Abuse prevention
5. **Input Validation** - Pydantic schemas
6. **SQL Injection Prevention** - SQLAlchemy ORM
7. **XSS Prevention** - Input sanitization
8. **File Validation** - Magic number checking

---

## Deployment Architecture

### Development

```
Developer Machine
├── Python 3.11 venv
├── PostgreSQL (local) + PostGIS
├── Supabase (cloud)
└── Uvicorn (hot reload)
```

### Production (Recommended)

```
┌──────────────────────────────────────┐
│          Load Balancer               │
│          (AWS ALB / Cloudflare)      │
└────────────┬─────────────────────────┘
             │
    ┌────────┴────────┐
    │                 │
┌───▼────┐      ┌────▼───┐
│ App    │      │ App    │  (Multiple instances)
│ Server │  ... │ Server │  Uvicorn + Gunicorn
│ (1)    │      │ (N)    │  4 workers each
└───┬────┘      └────┬───┘
    │                │
    └────────┬───────┘
             │
    ┌────────▼────────┐
    │   PostgreSQL    │  (Managed service)
    │   + PostGIS     │  Supabase / AWS RDS
    │   (Primary)     │
    └─────────────────┘
```

### Scaling Strategy

**Horizontal Scaling:**
- Multiple app instances behind load balancer
- Stateless design (JWT tokens)
- Database connection pooling

**Vertical Scaling:**
- Increase worker processes
- Database resources (CPU/RAM)

**Caching (Future):**
- Redis for expensive queries
- CDN for static assets (images)

---

## Performance Considerations

### Database Optimization
- GIST indexes for spatial queries
- Connection pooling (SQLAlchemy)
- Query optimization (avoid N+1)
- Selective field loading

### API Optimization
- Async endpoints where beneficial
- Pagination for large datasets
- Response compression (gzip)
- Image optimization (thumbnails)

### ML Optimization
- Model loaded once at startup
- Batch prediction (if needed)
- Image preprocessing optimization
- GPU support (future)

---

**Last Updated:** February 12, 2026  
**Version:** 1.0.0  
**Maintained by:** Backend Team (Person 1)
