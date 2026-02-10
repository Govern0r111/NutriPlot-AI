# Phase 6.1 & 6.2 Complete - Field Management API Guide

## 📋 Overview
Phase 6.1 (Field Creation) and 6.2 (Field Retrieval) are complete! You now have a fully functional Field Management API with geospatial capabilities using PostGIS.

---

## ✅ What Was Created

### **Phase 6.1 - Field Creation** ✓
- **File**: `backend/services/field_service.py` - Business logic service
- **File**: `backend/routes/field.py` - API endpoints
- **Endpoint**: `POST /api/v1/fields` - Create new field

**Features**:
- ✅ Extract user_id from JWT token automatically
- ✅ Validate coordinates using FieldCreate schema (min 3 points, ranges, auto-close)
- ✅ Check polygon validity with Shapely (no self-intersection)
- ✅ Create PostGIS POLYGON from coordinates
- ✅ Calculate area using ST_Area with geography cast
- ✅ Convert area to acres and hectares
- ✅ Save to database and return with GeoJSON

### **Phase 6.2 - Field Retrieval** ✓
- **Endpoints**:
  - `GET /api/v1/fields` - List user's fields with pagination
  - `GET /api/v1/fields/{field_id}` - Get single field details
  - `GET /api/v1/fields/statistics/summary` - Get field statistics

**Features**:
- ✅ Pagination (page, page_size parameters)
- ✅ Filter by user_id from JWT token
- ✅ Exclude soft-deleted fields
- ✅ Convert boundary to GeoJSON for response
- ✅ Optional crop_type filtering
- ✅ Ownership verification (403 if not authorized)
- ✅ 404 if field not found

### **BONUS - Field Update & Delete** ✓
- **Endpoints**:
  - `PATCH /api/v1/fields/{field_id}` - Update field (Phase 6.3)
  - `DELETE /api/v1/fields/{field_id}` - Soft delete field (Phase 6.4)

---

## 🗂️ File Structure

```
backend/
├── routes/
│   ├── field.py          # Field API endpoints ✓ NEW
│   └── auth.py           # Authentication endpoints ✓
├── services/
│   ├── field_service.py  # Field business logic ✓ NEW
│   └── auth_service.py   # Auth business logic ✓
├── schemas/
│   └── field.py          # Field validation schemas ✓
├── models/
│   └── field.py          # Field database model ✓
├── utils/
│   ├── geospatial.py     # Geospatial utilities ✓
│   └── auth_middleware.py # Auth dependencies ✓
└── main.py               # FastAPI app with field router ✓
```

---

## 🚀 Step-by-Step Usage Guide

### **Step 1: Start the Development Server**

```powershell
cd "c:\Users\Chintu\Downloads\NutriPlot-AI-main (1)\NutriPlot-AI-main\backend"

# Activate virtual environment (if not already active)
.\venv\Scripts\Activate.ps1

# Start server
python start.py
```

**Expected Output**:
```
🚀 Starting NutriPlot AI API...
✅ Database connection verified
PostgreSQL 15.x | PostGIS 3.x
✅ Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

### **Step 2: Test Field Creation - POST /api/v1/fields**

#### **Using Swagger UI** (Recommended for testing):
1. Open browser: http://localhost:8000/docs
2. Find **POST /api/v1/fields** endpoint
3. Click "Try it out"
4. Click "Authorize" and enter JWT token from login
5. Enter request body:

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

6. Click "Execute"

#### **Using curl**:
```powershell
$token = "your_jwt_token_here"

curl -X POST "http://localhost:8000/api/v1/fields" `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" `
  -d '{
    "name": "North Field",
    "crop_type": "Corn",
    "soil_type": "Clay Loam",
    "coordinates": [
      [-122.084, 37.422],
      [-122.083, 37.422],
      [-122.083, 37.421],
      [-122.084, 37.421],
      [-122.084, 37.422]
    ]
  }'
```

#### **Expected Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-uuid",
  "name": "North Field",
  "crop_type": "Corn",
  "soil_type": "Clay Loam",
  "description": "Main production field",
  "notes": null,
  "area_acres": 0.25,
  "area_hectares": 0.10,
  "boundary": {
    "type": "Polygon",
    "coordinates": [
      [
        [-122.084, 37.422],
        [-122.083, 37.422],
        [-122.083, 37.421],
        [-122.084, 37.421],
        [-122.084, 37.422]
      ]
    ]
  },
  "center": [-122.0835, 37.4215],
  "scan_count": 0,
  "created_at": "2026-02-10T12:00:00",
  "updated_at": "2026-02-10T12:00:00"
}
```

**What Happened**:
1. ✅ JWT token validated, user_id extracted
2. ✅ Coordinates validated (ranges, min points)
3. ✅ Polygon validated with Shapely (no self-intersection)
4. ✅ PostGIS POLYGON created from coordinates
5. ✅ Area calculated using ST_Area: 0.25 acres, 0.10 hectares
6. ✅ Field saved to database
7. ✅ Response includes GeoJSON boundary and center point

---

### **Step 3: Test Field Listing - GET /api/v1/fields**

#### **Using Swagger UI**:
1. Find **GET /api/v1/fields** endpoint
2. Click "Try it out"
3. Set parameters:
   - `page`: 1
   - `page_size`: 10
   - `crop_type`: (optional) "Corn"
4. Click "Execute"

#### **Using curl**:
```powershell
# Get all fields (paginated)
curl "http://localhost:8000/api/v1/fields?page=1&page_size=10" `
  -H "Authorization: Bearer $token"

# Filter by crop type
curl "http://localhost:8000/api/v1/fields?crop_type=Corn" `
  -H "Authorization: Bearer $token"
```

#### **Expected Response** (200 OK):
```json
{
  "total": 5,
  "page": 1,
  "page_size": 10,
  "fields": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "North Field",
      "crop_type": "Corn",
      "area_acres": 0.25,
      "area_hectares": 0.10,
      "boundary": {
        "type": "Polygon",
        "coordinates": [[...]]
      },
      "scan_count": 3,
      "created_at": "2026-02-10T12:00:00"
    },
    ...
  ]
}
```

**What Happened**:
1. ✅ User ID extracted from JWT
2. ✅ Query filtered by user_id
3. ✅ Soft-deleted fields excluded
4. ✅ Optional crop_type filter applied
5. ✅ Results paginated (offset calculated from page)
6. ✅ Each field includes GeoJSON boundary

---

### **Step 4: Test Get Single Field - GET /api/v1/fields/{id}**

#### **Using curl**:
```powershell
$fieldId = "550e8400-e29b-41d4-a716-446655440000"

curl "http://localhost:8000/api/v1/fields/$fieldId" `
  -H "Authorization: Bearer $token"
```

#### **Expected Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user-uuid",
  "name": "North Field",
  "crop_type": "Corn",
  "soil_type": "Clay Loam",
  "description": "Main production field",
  "area_acres": 0.25,
  "area_hectares": 0.10,
  "boundary": {
    "type": "Polygon",
    "coordinates": [[...]]
  },
  "center": [-122.0835, 37.4215],
  "scan_count": 0,
  "created_at": "2026-02-10T12:00:00",
  "updated_at": "2026-02-10T12:00:00"
}
```

#### **Error Cases**:
- **404 Not Found**: Field doesn't exist or doesn't belong to user
- **401 Unauthorized**: Missing or invalid JWT token

---

### **Step 5: Test Field Update - PATCH /api/v1/fields/{id}**

#### **Update Crop Type**:
```powershell
curl -X PATCH "http://localhost:8000/api/v1/fields/$fieldId" `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" `
  -d '{
    "crop_type": "Wheat",
    "notes": "Rotated crop this season"
  }'
```

#### **Update Boundary** (recalculates area):
```json
{
  "coordinates": [
    [-122.085, 37.423],
    [-122.082, 37.423],
    [-122.082, 37.420],
    [-122.085, 37.420],
    [-122.085, 37.423]
  ]
}
```

**Expected Response** (200 OK):
- Field updated with new values
- If boundary changed, area_acres and area_hectares recalculated
- updated_at timestamp refreshed

---

### **Step 6: Test Field Statistics - GET /api/v1/fields/statistics/summary**

#### **Using curl**:
```powershell
curl "http://localhost:8000/api/v1/fields/statistics/summary" `
  -H "Authorization: Bearer $token"
```

#### **Expected Response** (200 OK):
```json
{
  "total_fields": 5,
  "total_area_acres": 12.5,
  "total_area_hectares": 5.06,
  "average_field_size_acres": 2.5,
  "crops": {
    "Corn": 3,
    "Wheat": 1,
    "Soybeans": 1
  }
}
```

**What's Calculated**:
- Total number of fields (excluding soft-deleted)
- Combined area in acres and hectares
- Average field size
- Breakdown by crop type

---

### **Step 7: Test Field Deletion - DELETE /api/v1/fields/{id}**

#### **Using curl**:
```powershell
curl -X DELETE "http://localhost:8000/api/v1/fields/$fieldId" `
  -H "Authorization: Bearer $token"
```

#### **Expected Response** (200 OK):
```json
{
  "message": "Field deleted successfully",
  "deleted_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**What Happened**:
1. ✅ Ownership verified
2. ✅ `deleted_at` timestamp set (soft delete)
3. ✅ Field no longer appears in listings
4. ✅ Associated scans also soft-deleted (cascade)
5. ✅ Can be restored by clearing `deleted_at`

---

## 🧪 Testing with Postman

### **Collection Setup**:
1. Create new collection: "NutriPlot AI - Fields"
2. Add environment variables:
   - `base_url`: http://localhost:8000
   - `token`: (get from login endpoint)

### **Requests**:

**1. Create Field**
```
POST {{base_url}}/api/v1/fields
Authorization: Bearer {{token}}
Body (JSON):
{
  "name": "Test Field",
  "crop_type": "Corn",
  "coordinates": [[...]]
}
```

**2. List Fields**
```
GET {{base_url}}/api/v1/fields?page=1&page_size=10
Authorization: Bearer {{token}}
```

**3. Get Field**
```
GET {{base_url}}/api/v1/fields/{{field_id}}
Authorization: Bearer {{token}}
```

**4. Update Field**
```
PATCH {{base_url}}/api/v1/fields/{{field_id}}
Authorization: Bearer {{token}}
Body (JSON):
{
  "crop_type": "Wheat"
}
```

**5. Delete Field**
```
DELETE {{base_url}}/api/v1/fields/{{field_id}}
Authorization: Bearer {{token}}
```

---

## 📊 How Geospatial Features Work

### **Coordinate Validation**
```python
# Input coordinates
coordinates = [
    [-122.084, 37.422],  # [longitude, latitude]
    [-122.083, 37.422],
    [-122.083, 37.421],
    [-122.084, 37.421]
    # Missing closing point - auto-added!
]

# FieldCreate schema validates:
# 1. Each pair is [lng, lat]
# 2. Longitude: -180 to 180
# 3. Latitude: -90 to 90
# 4. Minimum 3 points
# 5. Auto-closes polygon
# 6. Shapely validation (no self-intersection)
```

### **PostGIS POLYGON Creation**
```python
# utils/geospatial.py
from geoalchemy2 import WKTElement

def coordinates_to_geometry(coordinates):
    # Convert to WKT format
    # POLYGON((-122.084 37.422, -122.083 37.422, ...))
    wkt = create_polygon_wkt(coordinates)
    
    # Create PostGIS geometry with SRID 4326 (WGS84)
    return WKTElement(wkt, srid=4326)
```

### **Area Calculation**
```python
# Uses PostGIS ST_Area with geography cast
# More accurate than Shapely for large areas
SELECT ST_Area(
    ST_GeogFromWKB(boundary)
) FROM fields WHERE id = ?

# Returns area in square meters
# Converted to acres: area_sqm / 4046.86
# Converted to hectares: area_sqm / 10000
```

### **GeoJSON Response**
```python
# Field model method
def get_boundary_geojson(self):
    # PostGIS to Shapely to GeoJSON
    shapely_geom = to_shape(self.boundary)
    geojson = mapping(shapely_geom)
    
    return {
        "type": "Polygon",
        "coordinates": [[[lng, lat], ...]]
    }
```

---

## 🐛 Common Issues & Solutions

### **Issue: "401 Unauthorized"**
**Cause**: Missing or invalid JWT token
**Solution**:
1. Login first: `POST /api/v1/auth/login`
2. Copy `access_token` from response
3. Add to header: `Authorization: Bearer <token>`

### **Issue: "404 Field not found"**
**Cause**: Field doesn't exist or doesn't belong to user
**Solution**:
- Check field_id is correct UUID
- Verify you own the field (different user_id)
- Check if field was soft-deleted

### **Issue: "Polygon validation failed"**
**Cause**: Invalid geometry (self-intersection, too few points)
**Solution**:
- Use minimum 3 points
- Ensure polygon doesn't cross itself
- Use tools like geojson.io to visualize
- Check coordinate order (counterclockwise)

### **Issue: "Longitude out of range"**
**Cause**: Coordinate not in valid range
**Solution**:
- Longitude: -180 to 180
- Latitude: -90 to 90
- Format: [longitude, latitude] (NOT [lat, lng])

---

## 🎯 What Can You Do Now?

### **✅ Available Features:**
- ✅ Create fields with geospatial boundaries
- ✅ Automatic area calculation (acres/hectares)
- ✅ List fields with pagination
- ✅ Filter by crop type
- ✅ Get individual field details
- ✅ Update field information
- ✅ Update field boundaries (recalculate area)
- ✅ Soft delete fields
- ✅ Get field statistics
- ✅ GeoJSON boundary format
- ✅ Center point calculation
- ✅ User ownership verification

### **🔜 Next Phase: Image Storage (Phase 7)**
After testing fields, Phase 7 will add:
- Image upload to Supabase Storage
- Thumbnail generation
- Public/signed URLs
- Integration with Scan endpoints

---

## 📚 Quick Reference

### **Endpoints Summary**

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | /api/v1/fields | Create field | ✓ |
| GET | /api/v1/fields | List fields | ✓ |
| GET | /api/v1/fields/{id} | Get field | ✓ |
| PATCH | /api/v1/fields/{id} | Update field | ✓ |
| DELETE | /api/v1/fields/{id} | Delete field | ✓ |
| GET | /api/v1/fields/statistics/summary | Get stats | ✓ |

### **Response Codes**

| Code | Meaning | When |
|------|---------|------|
| 200 | OK | Successful retrieval/update/delete |
| 201 | Created | Field created successfully |
| 400 | Bad Request | Invalid coordinates/data |
| 401 | Unauthorized | Missing/invalid token |
| 404 | Not Found | Field doesn't exist or no access |
| 500 | Server Error | Database/server error |

---

## ✨ Summary

**Phase 6.1 & 6.2 COMPLETE!** ✅

**Files Created**:
- ✅ services/field_service.py - Complete business logic
- ✅ routes/field.py - All 6 API endpoints
- ✅ main.py - Updated with field router

**Features Implemented**:
- ✅ Field creation with PostGIS POLYGON
- ✅ Area calculation (ST_Area with geography)
- ✅ Pagination and filtering
- ✅ GeoJSON boundary format
- ✅ Ownership verification
- ✅ Soft delete support
- ✅ Field statistics

**Testing**:
- ✅ Swagger UI at http://localhost:8000/docs
- ✅ All endpoints documented with examples
- ✅ Try creating fields, listing, updating, deleting

**Ready for Phase 7: Image Storage Integration!** 🚀

Want to test the Field API now, or proceed with Phase 7 (Image Storage)?
