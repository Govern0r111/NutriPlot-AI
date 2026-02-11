# Phase 12.1 & 12.2 Implementation Guide - Error Handling & Input Validation

**Status**: ✅ Complete (12.1 & 12.2)  
**Date**: February 11, 2026

---

## Overview

Phase 12.1 and 12.2 implement comprehensive error handling and input validation for the NutriPlot AI backend API.

### Features Implemented

1. **Global Exception Handlers** (Phase 12.1) - Consistent error responses
2. **Input Validation Utilities** (Phase 12.2) - Secure input validation

---

## Phase 12.1: Global Exception Handlers ✅

### Custom Exception Classes

Created `utils/exceptions.py` with application-specific exception hierarchy:

```python
NutriPlotException (base class)
├── ValidationError (400)
├── AuthenticationError (401)
├── AuthorizationError (403)
├── NotFoundError (404)
├── ConflictError (409)
├── RateLimitError (429)
├── ServerError (500)
└── ExternalServiceError (503)
```

**Usage Example:**
```python
from utils.exceptions import ValidationError

# Raise validation error
raise ValidationError(
    "Invalid coordinates",
    details={"lat": 100, "max": 90}
)
```

---

### Error Response Format

All errors return consistent JSON structure:

```json
{
  "success": false,
  "error": {
    "type": "ValidationError",
    "message": "Invalid latitude: 100. Must be between -90 and 90.",
    "status_code": 400,
    "timestamp": "2026-02-11T10:30:00Z",
    "details": {
      "field": "latitude",
      "value": 100,
      "min": -90,
      "max": 90
    },
    "path": "/api/v1/fields"
  }
}
```

---

### Exception Handlers

Created `utils/error_handlers.py` with handlers for:

1. **ValidationError (400)** - Invalid input data
2. **AuthenticationError (401)** - Missing/invalid credentials
3. **AuthorizationError (403)** - Insufficient permissions
4. **NotFoundError (404)** - Resource not found
5. **ConflictError (409)** - Resource conflicts
6. **ServerError (500)** - Internal errors
7. **Database Errors** - IntegrityError, OperationalError
8. **Generic Exception** - Catch-all for unexpected errors

---

### Registration

Handlers are registered in `main.py`:

```python
from utils.error_handlers import register_exception_handlers

# Register all exception handlers
register_exception_handlers(app)
```

---

## Phase 12.2: Input Validation ✅

### Validation Utilities

Created `utils/validators.py` with comprehensive validators:

#### 1. Coordinate Validation

```python
from utils.validators import validate_coordinates

# Validate lat/lng
lat, lng = validate_coordinates(37.4219, -122.0840)  # ✓ Pass

validate_latitude(100)  # ✗ Raises ValidationError
validate_longitude(-190)  # ✗ Raises ValidationError
```

**Features:**
- Latitude: -90 to 90
- Longitude: -180 to 180
- Polygon validation (min 3 points)
- Coordinate type checking

---

#### 2. String Validation

```python
from utils.validators import validate_field_name, validate_crop_type, sanitize_string

# Field name validation
name = validate_field_name("North Field")  # ✓ Pass
validate_field_name("Field@@@")  # ✗ Invalid characters

# Crop type validation
crop = validate_crop_type("Corn")  # ✓ Pass
validate_crop_type("Corn123")  # ✗ Numbers not allowed

# String sanitization
clean = sanitize_string("<script>alert('xss')</script>Hello")
# Returns: "Hello" (HTML stripped)
```

**Features:**
- Field names: Letters, numbers, spaces, hyphens, underscores
- Crop types: Letters, spaces, hyphens only
- Max length enforcement
- HTML tag removal
- Whitespace normalization

---

#### 3. File Validation

```python
from utils.validators import validate_image_file, validate_filename

# Image validation
data, filename = validate_image_file(file_bytes, "photo.jpg")  # ✓ Pass

validate_image_file(empty_bytes, "file.jpg")  # ✗ Empty file
validate_image_file(exe_bytes, "virus.exe")  # ✗ Invalid extension
validate_image_file(corrupt_data, "bad.jpg")  # ✗ Not a valid image

# Filename sanitization
safe_name = validate_filename("../../../etc/passwd")
# Returns: "passwd" (path stripped)
```

**Features:**
- File extensions: `.jpg`, `.jpeg`, `.png` only
- File size: Max 10MB (configurable)
- Image dimensions: 100x100 to 10000x10000 pixels
- Actual content verification (not just extension)
- Path traversal prevention

---

#### 4. Numeric Validation

```python
from utils.validators import validate_positive_number, validate_range

# Positive numbers
value = validate_positive_number(42)  # ✓ Pass
validate_positive_number(0)  # ✗ Must be > 0

# Range validation
score = validate_range(75, 0, 100)  # ✓ Pass
validate_range(150, 0, 100)  # ✗ Out of range
```

---

### Integration with Routes

Validators are integrated into API endpoints:

#### Field Creation Example:

```python
from utils.validators import validate_field_name, validate_crop_type, validate_polygon_coordinates

@router.post("/fields")
async def create_field(field_data: FieldCreate, ...):
    # Validate inputs (Phase 12.2)
    field_data.name = validate_field_name(field_data.name)
    field_data.crop_type = validate_crop_type(field_data.crop_type)
    field_data.coordinates = validate_polygon_coordinates(field_data.coordinates)
    
    # Create field
    field = FieldService.create_field(db, field_data, user_id)
    return field
```

#### Scan Upload Example:

```python
from utils.validators import validate_image_file, validate_coordinates

@router.post("/scans")
async def create_scan(image: UploadFile, latitude: float, longitude: float, ...):
    # Read and validate image (Phase 12.2)
    image_data = await image.read()
    validate_image_file(image_data, image.filename)
    
    # Validate coordinates (Phase 12.2)
    if latitude and longitude:
        validate_coordinates(latitude, longitude)
    
    # Create scan
    scan = ScanService.create_scan(...)
    return scan
```

---

## Testing

### Run Validation Tests

```bash
cd backend
python test_validation.py
```

### Test Results

```
✓ PASS - Coordinate Validation (10/10 tests)
✓ PASS - String Validation (10/10 tests)
✓ PASS - File Validation (8/8 tests)
✓ PASS - Numeric Validation (6/6 tests)
✓ PASS - Error Response Format

Overall: 5/5 test suites passed
🎉 All Phase 12.1 & 12.2 tests passed!
```

---

## Error Response Examples

### 1. Invalid Coordinates (400)

**Request:**
```bash
POST /api/v1/fields
{
  "name": "Test Field",
  "coordinates": [[-122, 100], [-122, 38], [-121, 38]]
}
```

**Response:**
```json
{
  "success": false,
  "error": {
    "type": "ValidationError",
    "message": "Invalid coordinates[0][1]: 100. Must be between -90 and 90.",
    "status_code": 400,
    "details": {
      "index": 0,
      "value": 100,
      "min": -90,
      "max": 90
    }
  }
}
```

---

### 2. Invalid Image File (400)

**Request:**
```bash
POST /api/v1/scans
Content-Type: multipart/form-data
file: malicious.exe
```

**Response:**
```json
{
  "success": false,
  "error": {
    "type": "ValidationError",
    "message": "Invalid image file type: .exe. Only JPEG and PNG allowed.",
    "status_code": 400,
    "details": {
      "extension": ".exe",
      "allowed": [".jpg", ".jpeg", ".png"]
    }
  }
}
```

---

### 3. Field Not Found (404)

**Request:**
```bash
GET /api/v1/fields/invalid-uuid
```

**Response:**
```json
{
  "success": false,
  "error": {
    "type": "NotFoundError",
    "message": "Field not found",
    "status_code": 404,
    "path": "/api/v1/fields/invalid-uuid"
  }
}
```

---

### 4. Database Integrity Error (409)

**Request:**
```bash
POST /api/v1/fields
{
  "name": "Duplicate Field",
  ...
}
```

**Response:**
```json
{
  "success": false,
  "error": {
    "type": "DatabaseError",
    "message": "Resource already exists",
    "status_code": 409,
    "details": {
      "database_error": "duplicate key value violates unique constraint"
    }
  }
}
```

---

## Security Benefits

### 1. SQL Injection Prevention
- All string inputs sanitized
- Parameterized queries used throughout
- No raw SQL with user input

### 2. XSS Prevention
- HTML tags stripped from all text inputs
- Output encoding in responses

### 3. Path Traversal Prevention
- Filenames sanitized (paths removed)
- No direct path concatenation

### 4. File Upload Security
- File type validation (content-based)
- File size limits enforced
- Image dimension checks
- Prevents malicious file execution

### 5. DoS Prevention
- Request size limits
- Image dimension limits
- String length limits

---

## Best Practices

### 1. Use Validators Early
```python
# ✓ Good - validate before processing
name = validate_field_name(input_name)
process_field(name)

# ✗ Bad - process then validate
process_field(input_name)
validate_field_name(input_name)
```

### 2. Raise Custom Exceptions
```python
# ✓ Good - use custom exceptions
from utils.exceptions import NotFoundError
raise NotFoundError(f"Field {field_id} not found")

# ✗ Bad - use HTTPException directly
raise HTTPException(status_code=404, detail="Not found")
```

### 3. Provide Detailed Error Info
```python
# ✓ Good - include details
raise ValidationError(
    "Invalid coordinate",
    details={"value": lat, "min": -90, "max": 90}
)

# ✗ Bad - vague message
raise ValidationError("Bad input")
```

---

## Files Created/Modified

### New Files:
1. `backend/utils/exceptions.py` - Custom exception classes
2. `backend/utils/error_handlers.py` - Global exception handlers
3. `backend/utils/validators.py` - Input validation utilities
4. `backend/test_validation.py` - Comprehensive test suite
5. `backend/PHASE_12_GUIDE.md` - This documentation

### Modified Files:
1. `backend/main.py` - Registered exception handlers
2. `backend/routes/scan.py` - Added validation to scan upload
3. `backend/routes/field.py` - Added validation to field creation
4. `docs/build-list-backend.md` - Marked Phase 12.1 & 12.2 complete

---

## Next Steps (Phase 12.3 & Beyond)

With Phase 12.1 and 12.2 complete, remaining work includes:

- **Phase 12.3**: Retry Logic for external API calls
- **Phase 13**: Security (CORS, Rate Limiting)
- **Phase 14**: Comprehensive Testing
- **Phase 15**: API Documentation

---

## Summary

✅ **Phase 12.1 Complete:**
- 8 custom exception classes
- 10+ exception handlers
- Consistent error response format
- Registered with FastAPI

✅ **Phase 12.2 Complete:**
- Coordinate validators (lat/lng, polygons)
- String validators (field names, crop types)
- File validators (images, filenames)
- Numeric validators (positive, range)
- HTML sanitization
- Path traversal prevention

**Total New Code:** ~700 lines of production code + 350 lines of tests

**Test Coverage:** 5/5 test suites passing (34 individual tests)

---

**Phase 12.1 & 12.2 Status: ✅ COMPLETE**
