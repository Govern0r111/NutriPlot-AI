# Backend API Development Build List - NutriPlot AI

**Your Name: Person 1 (Backend API Engineer)**

**Primary Technologies: Python, FastAPI, SQLAlchemy, GeoAlchemy2**

---

## Phase 1: Project Setup and Infrastructure

### 1.1 Initialize Python Project
- [x] Create backend directory in repository
- [x] Create Python virtual environment: `python -m venv venv`
- [x] Activate virtual environment
- [x] Create requirements.txt file
- [x] Create .env.example file for environment variables

### 1.2 Install Core Dependencies
- [x] Install FastAPI: `pip install fastapi`
- [x] Install Uvicorn server: `pip install uvicorn[standard]`
- [x] Install Pydantic for data validation: `pip install pydantic[email]`
- [x] Install Python-dotenv: `pip install python-dotenv`
- [ ] Update requirements.txt: `pip freeze > requirements.txt`

### 1.3 Install Database Dependencies
- [x] Install SQLAlchemy: `pip install sqlalchemy`
- [x] Install GeoAlchemy2: `pip install geoalchemy2`
- [x] Install Psycopg2 (PostgreSQL driver): `pip install psycopg2-binary`
- [x] Install Alembic for migrations: `pip install alembic`

### 1.4 Install Authentication Dependencies
- [x] Install PassLib for password hashing: `pip install passlib[bcrypt]`
- [x] Install PyJWT for JWT tokens: `pip install pyjwt`
- [x] Install Python-multipart for form handling: `pip install python-multipart`

### 1.5 Install Additional Libraries
- [x] Install Shapely for geospatial operations: `pip install shapely`
- [x] Install Pillow for image processing: `pip install pillow`
- [x] Install Requests for HTTP calls: `pip install requests`
- [x] Install TensorFlow for ML model: `pip install tensorflow`
- [x] Install NumPy: `pip install numpy`

### 1.6 Development Tools
- [x] Install Pytest for testing: `pip install pytest pytest-asyncio`
- [x] Install Black for code formatting: `pip install black`
- [x] Install Pylint for linting: `pip install pylint`
- [ ] Update requirements.txt with all dependencies

### 1.7 Initial Project Structure
- [x] Create main.py (FastAPI application entry point)
- [x] Create config.py (configuration management)
- [x] Create models/ directory (database models)
- [x] Create schemas/ directory (Pydantic schemas)
- [x] Create routes/ directory (API endpoints)
- [x] Create services/ directory (business logic)
- [x] Create utils/ directory (helper functions)
- [x] Create tests/ directory

---

## Phase 2: Configuration and Environment Setup

### 2.1 Environment Variables
- [x] Define DATABASE_URL variable
- [x] Define JWT_SECRET_KEY variable
- [x] Define JWT_ALGORITHM variable
- [x] Define JWT_EXPIRATION_HOURS variable
- [x] Define SUPABASE_URL and SUPABASE_KEY variables
- [x] Define CORS_ORIGINS for frontend URLs
- [x] Document all variables in .env.example

### 2.2 Configuration Module
- [x] Create Settings class using Pydantic BaseSettings
- [x] Load environment variables
- [x] Validate required configuration on startup
- [x] Create configuration accessor function
- [x] Add environment-specific configurations (dev, staging, prod)

### 2.3 Database Connection
- [ ] Create database engine using SQLAlchemy
- [ ] Configure connection pooling
- [ ] Create SessionLocal for database sessions
- [ ] Create get_db dependency for FastAPI
- [ ] Test database connection

---

## Phase 3: Database Models

### 3.1 User Model (if not using Supabase auth)
- [ ] Create User model class
- [ ] Define id, email, hashed_password fields
- [ ] Add created_at, updated_at timestamps
- [ ] Add email validation constraints
- [ ] Create unique index on email

### 3.2 Field Model
- [ ] Create Field model class
- [ ] Define id (UUID), user_id (FK) fields
- [ ] Define name, crop_type, soil_type fields
- [ ] Define boundary (GEOMETRY POLYGON) field
- [ ] Define area_acres, area_hectares fields
- [ ] Add created_at, updated_at, deleted_at timestamps
- [ ] Create indexes on user_id, boundary (GIST), deleted_at
- [ ] Add CASCADE delete relationship to user

### 3.3 Scan Model
- [ ] Create Scan model class
- [ ] Define id (UUID), field_id (FK), user_id (FK) fields
- [ ] Define image_url, thumbnail_url fields
- [ ] Define location (GEOMETRY POINT) field
- [ ] Define deficiency_detected, confidence_score fields
- [ ] Define severity, model_version fields
- [ ] Define processing_time_ms field
- [ ] Add created_at, deleted_at timestamps
- [ ] Create indexes on field_id, user_id, location (GIST), created_at
- [ ] Add CASCADE delete relationships

---

## Phase 4: Pydantic Schemas

### 4.1 Authentication Schemas
- [ ] Create UserRegister schema (email, password)
- [ ] Create UserLogin schema
- [ ] Create Token schema (access_token, token_type)
- [ ] Create TokenData schema (user_id, email)
- [ ] Add validation for email format
- [ ] Add validation for password strength

### 4.2 Field Schemas
- [ ] Create FieldCreate schema (name, crop_type, coordinates)
- [ ] Create FieldUpdate schema (partial updates)
- [ ] Create FieldResponse schema (all fields including computed)
- [ ] Create FieldList schema for pagination
- [ ] Add coordinate validation (lat/lng ranges)
- [ ] Add polygon validation (minimum points)

### 4.3 Scan Schemas
- [ ] Create ScanCreate schema (field_id, image, location)
- [ ] Create ScanResponse schema
- [ ] Create ScanList schema for pagination
- [ ] Create DiagnosisResult schema (class, confidence)

### 4.4 Prescription Schemas
- [ ] Create Prescription schema (deficiency, severity, amount, cost)
- [ ] Create PrescriptionDetail schema with calculations
- [ ] Add fertilizer recommendation details

---

## Phase 5: Authentication System

### 5.1 Password Hashing
- [ ] Create hash_password function using bcrypt
- [ ] Create verify_password function
- [ ] Set bcrypt cost factor to 12 rounds

### 5.2 JWT Token Management
- [ ] Create create_access_token function
- [ ] Create decode_token function
- [ ] Implement token expiration logic
- [ ] Handle token validation errors
- [ ] Create get_current_user dependency
- [ ] Create get_current_active_user dependency

### 5.3 Authentication Routes
- [ ] POST /api/v1/auth/register endpoint
- [ ] POST /api/v1/auth/login endpoint
- [ ] POST /api/v1/auth/refresh endpoint (optional)
- [ ] GET /api/v1/auth/me endpoint (get current user)
- [ ] Add input validation for all auth endpoints
- [ ] Add proper error handling with status codes

---

## Phase 6: Field Management API

### 6.1 Field Creation
- [ ] POST /api/v1/fields endpoint
- [ ] Extract user_id from JWT token
- [ ] Validate coordinate array (minimum 3 points)
- [ ] Check for closed polygon (first = last point)
- [ ] Validate polygon doesn't self-intersect using Shapely
- [ ] Create PostGIS POLYGON from coordinates
- [ ] Calculate area using ST_Area with geography cast
- [ ] Convert area to acres and hectares
- [ ] Save field to database
- [ ] Return created field with calculated area

### 6.2 Field Retrieval
- [ ] GET /api/v1/fields endpoint (list user's fields)
- [ ] Implement pagination (limit, offset parameters)
- [ ] Filter by user_id from token
- [ ] Exclude soft-deleted fields
- [ ] Convert boundary to GeoJSON for response
- [ ] Add optional filtering by crop_type
- [ ] GET /api/v1/fields/{field_id} endpoint (single field)
- [ ] Verify field belongs to authenticated user
- [ ] Return 404 if not found, 403 if not authorized

### 6.3 Field Update
- [ ] PATCH /api/v1/fields/{field_id} endpoint
- [ ] Verify ownership before update
- [ ] Allow updating name, crop_type, soil_type
- [ ] Allow updating boundary with area recalculation
- [ ] Validate new boundary if provided
- [ ] Update updated_at timestamp

### 6.4 Field Deletion
- [ ] DELETE /api/v1/fields/{field_id} endpoint
- [ ] Verify ownership
- [ ] Implement soft delete (set deleted_at)
- [ ] Cascade soft delete to associated scans
- [ ] Return success message

---

## Phase 7: Image Storage Integration

### 7.1 Supabase Storage Setup
- [ ] Initialize Supabase client with credentials
- [ ] Create bucket configuration (leaf-scans, leaf-thumbnails)
- [ ] Implement authentication for storage access

### 7.2 Image Upload Functions
- [ ] Create upload_image function
- [ ] Generate unique filename (UUID + extension)
- [ ] Upload to Supabase storage bucket
- [ ] Get public/signed URL
- [ ] Handle upload errors gracefully
- [ ] Implement retry logic for transient failures

### 7.3 Thumbnail Generation
- [ ] Create generate_thumbnail function
- [ ] Resize image to 300x300 using Pillow
- [ ] Maintain aspect ratio with padding
- [ ] Upload thumbnail to separate bucket
- [ ] Return thumbnail URL

---

## Phase 8: Machine Learning Integration

### 8.1 Model Loading
- [ ] Create ml_engine.py module
- [ ] Load model file on application startup (global variable)
- [ ] Verify model file exists and is valid
- [ ] Handle model loading errors
- [ ] Log model version information

### 8.2 Image Preprocessing
- [ ] Create preprocess_image function
- [ ] Decode image bytes to NumPy array
- [ ] Resize to 224x224 pixels
- [ ] Apply MobileNetV2 preprocessing
- [ ] Add batch dimension
- [ ] Return preprocessed tensor

### 8.3 Inference Function
- [ ] Create predict_deficiency function
- [ ] Accept image file or URL
- [ ] Preprocess image
- [ ] Run model.predict()
- [ ] Extract class probabilities
- [ ] Map numeric prediction to class names
- [ ] Return class label and confidence score
- [ ] Log inference time
- [ ] Handle prediction errors

### 8.4 Confidence Thresholding
- [ ] Implement low confidence detection (< 0.7)
- [ ] Return "inconclusive" for low confidence
- [ ] Log low confidence cases for review

---

## Phase 9: Diagnostic Workflow API

### 9.1 Scan Creation Endpoint
- [ ] POST /api/v1/scans endpoint
- [ ] Accept multipart/form-data with image file
- [ ] Accept field_id and GPS coordinates
- [ ] Verify field exists and belongs to user
- [ ] Compress image if needed (fallback)
- [ ] Upload image to storage
- [ ] Generate thumbnail
- [ ] Call ML inference function
- [ ] Create scan record in database
- [ ] Return scan result immediately
- [ ] Handle all error scenarios

### 9.2 Scan Retrieval
- [ ] GET /api/v1/scans endpoint (list user's scans)
- [ ] Implement pagination
- [ ] Filter by field_id if provided
- [ ] Filter by deficiency type if provided
- [ ] Sort by created_at descending
- [ ] GET /api/v1/scans/{scan_id} endpoint (single scan)
- [ ] Verify ownership
- [ ] Return complete scan details

### 9.3 Scan Deletion
- [ ] DELETE /api/v1/scans/{scan_id} endpoint
- [ ] Verify ownership
- [ ] Soft delete scan record
- [ ] Optionally delete image from storage

---

## Phase 10: Prescription Engine

### 10.1 Deficiency Analysis
- [ ] Create analyze_field_health function
- [ ] Retrieve all scans for field
- [ ] Group by deficiency type
- [ ] Calculate percentage of each deficiency
- [ ] Determine dominant deficiency
- [ ] Calculate average confidence score
- [ ] Classify severity (mild/moderate/severe)

### 10.2 Fertilizer Calculation
- [ ] Create calculate_fertilizer function
- [ ] Define application rates lookup table
- [ ] Select rate based on deficiency and severity
- [ ] Multiply rate by field area
- [ ] Return fertilizer type and quantity in kg
- [ ] Add cost estimation if pricing available

### 10.3 Prescription Endpoint
- [ ] GET /api/v1/prescriptions/{field_id} endpoint
- [ ] Verify field ownership
- [ ] Call analysis function
- [ ] Call calculation function
- [ ] Format prescription response
- [ ] Include calculation breakdown
- [ ] Include application timing recommendations
- [ ] Include safety notes
- [ ] Return detailed prescription object

---

## Phase 11: Geospatial Queries

### 11.1 Spatial Query Functions
- [ ] Create point_in_polygon query function
- [ ] Create nearby_fields query function (within radius)
- [ ] Create field_intersects query function
- [ ] Test spatial index usage with EXPLAIN ANALYZE

### 11.2 Spatial Analysis Endpoints
- [ ] GET /api/v1/fields/at-location endpoint (find field at coordinates)
- [ ] Implement ST_Contains query
- [ ] Return field if found, 404 if not
- [ ] GET /api/v1/scans/nearby endpoint (scans within radius)
- [ ] Implement ST_DWithin query

---

## Phase 12: Error Handling and Validation

### 12.1 Global Exception Handlers
- [ ] Create custom exception classes
- [ ] Implement ValidationError handler (400)
- [ ] Implement AuthenticationError handler (401)
- [ ] Implement AuthorizationError handler (403)
- [ ] Implement NotFoundError handler (404)
- [ ] Implement ServerError handler (500)
- [ ] Format consistent error responses

### 12.2 Input Validation
- [ ] Validate all coordinate ranges (lat: -90 to 90, lng: -180 to 180)
- [ ] Validate field names (max length, allowed characters)
- [ ] Validate image file types (JPEG, PNG only)
- [ ] Validate image file sizes (max 10MB)
- [ ] Sanitize string inputs to prevent injection

### 12.3 Retry Logic
- [ ] Implement retry decorator for external calls
- [ ] Configure exponential backoff
- [ ] Set maximum retry attempts (3)
- [ ] Log retry attempts

---

## Phase 13: Security Implementation

### 13.1 CORS Configuration
- [ ] Configure CORS middleware in FastAPI
- [ ] Allow only frontend domain origins
- [ ] Allow credentials
- [ ] Restrict allowed methods and headers

### 13.2 Rate Limiting
- [ ] Install slowapi: `pip install slowapi`
- [ ] Configure rate limiter
- [ ] Set global rate limit (100 requests/minute)
- [ ] Set scan endpoint limit (10 requests/minute)
- [ ] Return 429 Too Many Requests on limit exceeded

### 13.3 Input Sanitization
- [ ] Sanitize all string inputs
- [ ] Strip HTML tags from user input
- [ ] Validate file uploads are actually images
- [ ] Prevent path traversal in filenames

---

## Phase 14: Testing

### 14.1 Unit Tests
- [ ] Test password hashing and verification
- [ ] Test JWT token creation and validation
- [ ] Test area calculation functions
- [ ] Test fertilizer calculation logic
- [ ] Test coordinate validation
- [ ] Test polygon validation
- [ ] Achieve 70%+ code coverage

### 14.2 Integration Tests
- [ ] Test registration flow
- [ ] Test login flow
- [ ] Test field creation with valid/invalid data
- [ ] Test scan creation workflow
- [ ] Test prescription generation
- [ ] Test authentication middleware
- [ ] Test database transactions

### 14.3 API Tests
- [ ] Test all endpoints with valid requests
- [ ] Test all endpoints with invalid data
- [ ] Test authentication failures
- [ ] Test authorization failures
- [ ] Test pagination
- [ ] Test error responses

---

## Phase 15: Documentation

### 15.1 API Documentation
- [ ] Add docstrings to all endpoint functions
- [ ] Add description to all Pydantic models
- [ ] Add examples to schemas
- [ ] Document error responses
- [ ] Review auto-generated Swagger UI at /docs
- [ ] Add API usage examples

### 15.2 Code Documentation
- [ ] Add module-level docstrings
- [ ] Document complex functions
- [ ] Add inline comments for tricky logic
- [ ] Document configuration options

### 15.3 Developer Documentation
- [ ] Write backend/README.md
- [ ] Document setup instructions
- [ ] Document environment variables
- [ ] Document database migrations
- [ ] Document API architecture
- [ ] Create troubleshooting guide

---

## Phase 16: Logging and Monitoring

### 16.1 Logging Setup
- [ ] Configure Python logging module
- [ ] Set up structured logging (JSON format)
- [ ] Log all incoming requests with user_id
- [ ] Log all database operations
- [ ] Log ML inference operations with timing
- [ ] Log errors with full stack traces
- [ ] Configure log levels for different environments

### 16.2 Monitoring Integration
- [ ] Integrate error tracking (Sentry or similar)
- [ ] Add application performance monitoring
- [ ] Monitor database query performance
- [ ] Monitor API response times
- [ ] Set up alerts for error rates

---

## Phase 17: Deployment Preparation

### 17.1 Production Configuration
- [ ] Create production environment variables
- [ ] Configure production database URL
- [ ] Set secure JWT secret key
- [ ] Configure production CORS origins
- [ ] Disable debug mode

### 17.2 Database Migrations
- [ ] Initialize Alembic: `alembic init migrations`
- [ ] Configure alembic.ini with database URL
- [ ] Generate initial migration
- [ ] Test migration up and down
- [ ] Document migration commands

### 17.3 Deployment Scripts
- [ ] Create start script (uvicorn with production settings)
- [ ] Create health check endpoint: GET /api/v1/health
- [ ] Configure number of worker processes
- [ ] Set up process manager (systemd or supervisor)

---

## Phase 18: Performance Optimization

### 18.1 Database Optimization
- [ ] Verify all indexes are created
- [ ] Run EXPLAIN ANALYZE on slow queries
- [ ] Implement query result caching for expensive operations
- [ ] Configure database connection pooling

### 18.2 API Optimization
- [ ] Implement response caching where appropriate
- [ ] Optimize serialization of large GeoJSON responses
- [ ] Implement lazy loading for related objects
- [ ] Compress API responses with gzip

---

## Ongoing Maintenance Tasks

### Regular Updates
- [ ] Update dependencies monthly for security patches
- [ ] Monitor error tracking for issues
- [ ] Review slow query logs
- [ ] Update API documentation with changes

### Monitoring
- [ ] Monitor API response times
- [ ] Monitor error rates
- [ ] Monitor database performance
- [ ] Monitor ML inference times

---

## Success Criteria

Your backend is complete when:
- ✅ All authentication endpoints work correctly
- ✅ Users can create, read, update, delete fields
- ✅ Images can be uploaded and stored
- ✅ ML model successfully classifies images
- ✅ Prescriptions are calculated accurately
- ✅ All endpoints have proper error handling
- ✅ API documentation is complete and accurate
- ✅ Security measures are implemented
- ✅ Tests achieve 70%+ coverage
- ✅ Performance meets requirements (<500ms response time)

**Total Estimated Time: 5-7 weeks for one developer**
