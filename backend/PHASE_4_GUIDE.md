# Phase 4 Complete - Pydantic Schemas Guide

## 📋 Overview
Phase 4.1, 4.2, 4.3, and 4.4 are complete! You now have comprehensive Pydantic schemas for request validation, response formatting, and data serialization throughout your API.

---

## ✅ What Was Created

### **Phase 4.1 - Authentication Schemas** ✓ (Already Complete)
- **File**: `backend/schemas/auth.py`
- **Schemas**: 
  - `UserCreate` - User registration with email/password validation
  - `UserLogin` - Login credentials
  - `UserResponse` - User data response
  - `TokenResponse` - JWT token response with user data
  - `GoogleAuthRequest` - Google OAuth token
  - `RefreshTokenRequest` - Refresh token handling
  - `PasswordResetRequest` - Password reset flow
  - `MessageResponse` - Generic message responses

### **Phase 4.2 - Field Schemas** ✓ NEW!
- **File**: `backend/schemas/field.py`
- **Schemas**:
  - `FieldCreate` - Create new field with coordinate validation
  - `FieldUpdate` - Update existing field (partial)
  - `FieldResponse` - Complete field data with GeoJSON
  - `FieldListItem` - Simplified field for lists
  - `FieldListResponse` - Paginated field list
  - `FieldStatistics` - Field health statistics
  - `CoordinatePair` - Helper for [lng, lat] pairs

**Key Features**:
- ✅ Automatic coordinate validation (lat/lng ranges)
- ✅ Polygon validation using Shapely
- ✅ Auto-close polygon feature
- ✅ Self-intersection detection
- ✅ Minimum area validation

### **Phase 4.3 - Scan Schemas** ✓ NEW!
- **File**: `backend/schemas/scan.py`
- **Schemas**:
  - `ScanCreate` - Create new scan with GPS location
  - `ScanResponse` - Complete scan data with ML results
  - `ScanListItem` - Simplified scan for lists
  - `ScanListResponse` - Paginated scan list
  - `LocationPoint` - GPS coordinate validation
  - `DiagnosisResult` - ML diagnosis results
  - `ScanFilterParams` - Query filters for scans
  - `ScanStatistics` - Aggregated scan statistics

### **Phase 4.4 - Prescription Schemas** ✓ NEW!
- **File**: `backend/schemas/prescription.py`
- **Schemas**:
  - `PrescriptionResponse` - Complete prescription with recommendations
  - `PrescriptionRequest` - Request prescription generation
  - `DeficiencyAnalysis` - Deficiency analysis results
  - `FertilizerRecommendation` - Fertilizer suggestions with quantities
  - `ApplicationTiming` - When and how to apply
  - `PrescriptionSummary` - Simplified prescription summary

### **Phase 4.5 - Common Schemas** ✓ BONUS!
- **File**: `backend/schemas/common.py`
- **Schemas**:
  - `PaginationParams` - Pagination helper with offset calculation
  - `ErrorResponse` - Standardized error responses
  - `SuccessResponse` - Standardized success responses
  - `DeleteResponse` - Delete operation responses
  - `HealthResponse` - Health check responses
  - `SortParams` - Sorting parameters
  - `DateRangeFilter` - Date filtering

---

## 🗂️ Schema Organization

```
backend/schemas/
├── __init__.py          # Exports all schemas
├── auth.py             # Authentication schemas ✓
├── field.py            # Field schemas ✓
├── scan.py             # Scan schemas ✓
├── prescription.py     # Prescription schemas ✓
└── common.py           # Common/shared schemas ✓
```

---

## 🚀 Step-by-Step Usage Guide

### **Step 1: Import Schemas**

```python
# Import from schemas package
from schemas import (
    FieldCreate,
    FieldResponse,
    ScanCreate,
    ScanResponse,
    PaginationParams
)

# Or import directly
from schemas.field import FieldCreate, FieldUpdate
from schemas.scan import ScanCreate
```

---

### **Step 2: Using FieldCreate Schema**

#### **Example: Create Field Request**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from schemas import FieldCreate, FieldResponse
from utils.database import get_db
from models import Field
from utils.geospatial import coordinates_to_geometry

router = APIRouter()

@router.post("/fields", response_model=FieldResponse)
async def create_field(
    field_data: FieldCreate,
    db: Session = Depends(get_db),
    user_id: str = "user-123"  # From auth
):
    # Validation happens automatically!
    # - Coordinates are validated
    # - Polygon is checked for validity
    # - Auto-closed if needed
    
    # Create geometry from validated coordinates
    geometry = coordinates_to_geometry(field_data.coordinates)
    
    # Create field
    field = Field(
        user_id=user_id,
        name=field_data.name,
        crop_type=field_data.crop_type,
        soil_type=field_data.soil_type,
        description=field_data.description,
        boundary=geometry
    )
    
    db.add(field)
    db.commit()
    db.refresh(field)
    
    return field
```

#### **Example Request Body**:
```json
{
  "name": "North Field",
  "crop_type": "Corn",
  "soil_type": "Clay Loam",
  "description": "Main production field",
  "coordinates": [
    [-122.084, 37.422],
    [-122.083, 37.422],
    [-122.083, 37.421],
    [-122.084, 37.421],
    [-122.084, 37.422]
  ]
}
```

#### **Automatic Validation**:
- ✅ Validates each coordinate is [lng, lat]
- ✅ Checks lng is between -180 and 180
- ✅ Checks lat is between -90 and 90
- ✅ Ensures minimum 3 points
- ✅ Auto-closes polygon if not closed
- ✅ Checks for self-intersections using Shapely
- ✅ Validates minimum area

---

### **Step 3: Using FieldUpdate Schema**

```python
@router.patch("/fields/{field_id}", response_model=FieldResponse)
async def update_field(
    field_id: str,
    field_update: FieldUpdate,
    db: Session = Depends(get_db)
):
    field = db.query(Field).filter_by(id=field_id).first()
    
    # Update only provided fields (partial update)
    update_data = field_update.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        if key == 'coordinates':
            # Update geometry if coordinates provided
            value = coordinates_to_geometry(value)
            key = 'boundary'
        setattr(field, key, value)
    
    db.commit()
    return field
```

#### **Example Update Request** (partial):
```json
{
  "crop_type": "Wheat",
  "notes": "Rotated crop this season"
}
```

---

### **Step 4: Using ScanCreate Schema**

```python
from schemas import ScanCreate, ScanResponse
from utils.geospatial import point_to_geometry

@router.post("/scans", response_model=ScanResponse)
async def create_scan(
    scan_data: ScanCreate,
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = "user-123"
):
    # Validation happens automatically for location
    
    # Create location geometry
    location_geom = None
    if scan_data.location:
        location_geom = point_to_geometry(
            scan_data.location.lat,
            scan_data.location.lng
        )
    
    # Upload image (simplified)
    image_url = upload_to_storage(image)
    
    # Create scan
    scan = Scan(
        field_id=scan_data.field_id,
        user_id=user_id,
        image_url=image_url,
        location=location_geom
    )
    
    db.add(scan)
    db.commit()
    
    return scan
```

#### **Example Request**:
```json
{
  "field_id": "550e8400-e29b-41d4-a716-446655440000",
  "location": {
    "lat": 37.4219,
    "lng": -122.0840
  }
}
```

---

### **Step 5: Using Pagination**

```python
from schemas import PaginationParams, FieldListResponse

@router.get("/fields", response_model=FieldListResponse)
async def list_fields(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db),
    user_id: str = "user-123"
):
    # Get total count
    total = db.query(Field).filter_by(user_id=user_id).count()
    
    # Get paginated results
    fields = db.query(Field)\
        .filter_by(user_id=user_id)\
        .offset(pagination.offset)\
        .limit(pagination.page_size)\
        .all()
    
    return FieldListResponse(
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        fields=fields
    )
```

#### **Query Parameters**:
```
GET /api/v1/fields?page=1&page_size=10
```

---

### **Step 6: Error Handling**

```python
from schemas import ErrorResponse
from fastapi import HTTPException

@router.post("/fields")
async def create_field(field_data: FieldCreate):
    try:
        # Pydantic will validate automatically
        # If validation fails, FastAPI returns 422 with details
        ...
    except Exception as e:
        # Custom error handling
        raise HTTPException(
            status_code=400,
            detail={
                "error": "FieldCreationError",
                "message": str(e)
            }
        )
```

#### **Auto-Generated Error Response** (422):
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "coordinates", 0],
      "msg": "Longitude 200 at index 0 out of range (-180 to 180)",
      "input": [200, 37.422]
    }
  ]
}
```

---

## 🧪 Testing Schemas

### **Test 1: Field Creation Validation**

```python
# test_schemas.py
from schemas import FieldCreate
import pytest

def test_field_create_valid():
    """Test valid field creation"""
    data = {
        "name": "Test Field",
        "crop_type": "Corn",
        "coordinates": [
            [-122.084, 37.422],
            [-122.083, 37.422],
            [-122.083, 37.421],
            [-122.084, 37.421],
            [-122.084, 37.422]
        ]
    }
    
    field = FieldCreate(**data)
    assert field.name == "Test Field"
    assert len(field.coordinates) == 5


def test_field_create_invalid_coordinates():
    """Test invalid coordinates"""
    data = {
        "name": "Test Field",
        "coordinates": [
            [200, 37.422],  # Invalid longitude
            [-122.083, 37.422]
        ]
    }
    
    with pytest.raises(ValueError) as exc:
        FieldCreate(**data)
    
    assert "out of range" in str(exc.value)


def test_field_auto_close_polygon():
    """Test polygon auto-close"""
    data = {
        "name": "Test Field",
        "coordinates": [
            [-122.084, 37.422],
            [-122.083, 37.422],
            [-122.083, 37.421],
            [-122.084, 37.421]
            # Missing closing point
        ]
    }
    
    field = FieldCreate(**data)
    # Should auto-close: first point = last point
    assert field.coordinates[0] == field.coordinates[-1]
    assert len(field.coordinates) == 5
```

### **Run Tests**:
```powershell
cd "NutriPlot-AI-main\backend"
pytest test_schemas.py -v
```

---

## 📊 Schema Validation Features

### **Field Schemas**

✅ **Coordinate Validation**:
- Longitude: -180 to 180
- Latitude: -90 to 90
- Minimum 3 points
- Auto-close polygon
- Check self-intersections
- Minimum area validation

✅ **String Validation**:
- Name: 1-255 characters
- Crop/Soil type: max 100 characters
- Description: max 1000 characters

### **Scan Schemas**

✅ **Location Validation**:
- Latitude range check
- Longitude range check
- Optional (can be null)

✅ **Filter Validation**:
- Confidence: 0-1 range
- Date range validation
- UUID format for IDs

### **Common Features**

✅ **Pagination**:
- Page: minimum 1
- Page size: 1-100
- Auto-calculate offset

✅ **Response Formatting**:
- Consistent structure
- Include examples
- from_attributes support

---

## 🎯 Next Steps

### **✅ What You Have Now:**
- Complete Pydantic schemas for all entities
- Automatic request validation
- Response serialization
- Coordinate validation
- Polygon geometry validation
- Pagination support
- Error handling schemas

### **🔜 Ready for Phase 6: Field Management API**

Phase 6 will create the actual API endpoints using these schemas:
- POST /api/v1/fields - Create field
- GET /api/v1/fields - List fields
- GET /api/v1/fields/{id} - Get field details
- PATCH /api/v1/fields/{id} - Update field
- DELETE /api/v1/fields/{id} - Delete field

---

## 📚 Quick Reference

### **Import Patterns**

```python
# Import specific schemas
from schemas.field import FieldCreate, FieldResponse

# Import from package
from schemas import FieldCreate, ScanCreate, PaginationParams

# Use in FastAPI
@router.post("/fields", response_model=FieldResponse)
async def create_field(data: FieldCreate):
    ...
```

### **Common Patterns**

```python
# Partial update
update_data = field_update.model_dump(exclude_unset=True)

# With examples in docs
class FieldCreate(BaseModel):
    class Config:
        json_schema_extra = {"example": {...}}

# From database model
class FieldResponse(BaseModel):
    class Config:
        from_attributes = True
```

---

## 🐛 Common Issues & Solutions

### **Issue: "Field required"**
**Solution**: Make field Optional or provide default value
```python
crop_type: Optional[str] = None
```

### **Issue: "Invalid coordinates"**
**Solution**: Ensure format is [[lng, lat], [lng, lat], ...]
```python
# Correct
coordinates = [[-122.084, 37.422], [-122.083, 37.422]]

# Wrong (lat, lng reversed)
coordinates = [[37.422, -122.084]]  # ❌
```

### **Issue: "Self-intersecting polygon"**
**Solution**: Ensure polygon doesn't cross itself
```python
# Use online tool to visualize: geojson.io
```

---

## ✨ Summary

**Phase 4 COMPLETE!** ✅

Files Created:
- ✅ schemas/auth.py (already existed)
- ✅ schemas/field.py (NEW)
- ✅ schemas/scan.py (NEW)
- ✅ schemas/prescription.py (NEW)
- ✅ schemas/common.py (NEW)
- ✅ schemas/__init__.py (updated)

Features:
- ✅ Comprehensive validation
- ✅ Auto-close polygons
- ✅ Shapely geometry validation
- ✅ GPS coordinate validation
- ✅ Pagination support
- ✅ Error handling schemas
- ✅ Response formatting

**Ready to build API endpoints in Phase 6!** 🚀

Want to proceed with Phase 6 (Field Management API)?
