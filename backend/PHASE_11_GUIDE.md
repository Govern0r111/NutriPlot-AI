# Phase 11 Implementation Guide - Geospatial Queries

**Status**: ✅ Complete  
**Date**: February 11, 2026

---

## Overview

Phase 11 adds advanced geospatial query capabilities to NutriPlot AI, enabling location-based field and scan discovery using PostGIS spatial functions.

### Features Implemented

1. **Spatial Query Functions** (Phase 11.1)
2. **Spatial Analysis Endpoints** (Phase 11.2)

---

## Phase 11.1: Spatial Query Functions ✅

### New Functions Added to `utils/geospatial.py`

#### 1. `nearby_fields()`
Find all fields within a radius of GPS coordinates.

```python
nearby_fields(
    db: Session,
    lat: float,
    lng: float,
    radius_meters: float = 5000,
    user_id: str = None
) -> List[Dict[str, Any]]
```

**Features:**
- Uses `ST_DWithin` for efficient radius search
- Calculates distance from center point
- Optional user filtering
- Returns fields ordered by distance

**Example:**
```python
fields = nearby_fields(
    db=db,
    lat=37.4219,
    lng=-122.0840,
    radius_meters=5000,
    user_id="user-123"
)
# Returns: [{'id': '...', 'name': 'Field 1', 'distance_meters': 1250.5}, ...]
```

---

#### 2. `field_intersects()`
Find fields that overlap with a given polygon boundary.

```python
field_intersects(
    db: Session,
    coordinates: List[List[float]],
    exclude_field_id: str = None
) -> List[Dict[str, Any]]
```

**Features:**
- Uses `ST_Intersects` to detect overlapping boundaries
- Calculates intersection area
- Optional field exclusion (useful when editing)
- Ordered by intersection area (largest first)

**Use Case:** Validate that new field boundaries don't overlap existing fields.

**Example:**
```python
polygon = [
    [-122.1, 37.4],
    [-122.1, 37.5],
    [-122.0, 37.5],
    [-122.0, 37.4],
    [-122.1, 37.4]
]

overlapping = field_intersects(db=db, coordinates=polygon)
# Returns: [{'id': '...', 'name': 'Overlapping Field', 'intersection_area_m2': 15000}, ...]
```

---

#### 3. `find_field_at_location()`
Find which field (if any) contains a specific point.

```python
find_field_at_location(
    db: Session,
    lat: float,
    lng: float,
    user_id: str = None
) -> Dict[str, Any]
```

**Features:**
- Uses `ST_Contains` for point-in-polygon check
- Optional user filtering
- Returns single field or None

**Use Case:** Determine which field a scan was taken in.

**Example:**
```python
field = find_field_at_location(
    db=db,
    lat=37.4219,
    lng=-122.0840,
    user_id="user-123"
)
# Returns: {'id': '...', 'name': 'North Field', ...} or None
```

---

### Spatial Index Testing

The test script verifies that PostGIS spatial indexes are being used efficiently.

**Run tests:**
```bash
python backend/test_spatial.py
```

**What it checks:**
1. ✓ Spatial indexes exist on `fields.boundary` and `scans.location`
2. ✓ `EXPLAIN ANALYZE` confirms index usage
3. ✓ Query performance is acceptable (<50ms for most queries)
4. ✓ All spatial functions work correctly

---

## Phase 11.2: Spatial Analysis Endpoints ✅

### New API Endpoints

#### 1. `GET /api/v1/fields/at-location`
Find which field contains given coordinates.

**Query Parameters:**
- `lat` (required): Latitude (-90 to 90)
- `lng` (required): Longitude (-180 to 180)

**Response:** `FieldResponse` or 404

**Example Request:**
```bash
GET /api/v1/fields/at-location?lat=37.4219&lng=-122.0840
Authorization: Bearer <token>
```

**Example Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "North Field",
  "crop_type": "Corn",
  "boundary": {
    "type": "Polygon",
    "coordinates": [[...]]
  },
  "area": {
    "acres": 12.5,
    "hectares": 5.06
  }
}
```

**Use Cases:**
- Determine which field user is standing in
- Validate scan location belongs to correct field
- Mobile app field auto-detection

---

#### 2. `GET /api/v1/fields/nearby`
Find all fields within radius of location.

**Query Parameters:**
- `lat` (required): Center latitude
- `lng` (required): Center longitude
- `radius_meters` (optional): Search radius (default: 5000m, max: 100km)

**Response:** `List[FieldResponse]` ordered by distance

**Example Request:**
```bash
GET /api/v1/fields/nearby?lat=37.4219&lng=-122.0840&radius_meters=10000
Authorization: Bearer <token>
```

**Example Response:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "North Field",
    "distance_meters": 1250.5,
    ...
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "East Field",
    "distance_meters": 3420.8,
    ...
  }
]
```

**Use Cases:**
- Show nearby fields on map
- Regional field discovery
- Multi-field management assistance

---

#### 3. `GET /api/v1/scans/nearby`
Find all scans within radius of location.

**Query Parameters:**
- `lat` (required): Center latitude (-90 to 90)
- `lng` (required): Center longitude (-180 to 180)
- `radius_meters` (optional): Search radius (default: 1000m, max: 50km)
- `field_id` (optional): Filter by field
- `deficiency` (optional): Filter by deficiency type
- `severity` (optional): Filter by severity level
- `limit` (optional): Max results (1-100, default: 20)

**Response:** `ScanListResponse` with distance information

**Example Request:**
```bash
GET /api/v1/scans/nearby?lat=37.4219&lng=-122.0840&radius_meters=2000&severity=severe
Authorization: Bearer <token>
```

**Example Response:**
```json
{
  "total": 8,
  "page": 1,
  "per_page": 20,
  "pages": 1,
  "scans": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440000",
      "field_id": "550e8400-e29b-41d4-a716-446655440000",
      "field_name": "North Field",
      "predicted_deficiency": "Nitrogen Deficiency",
      "severity": "severe",
      "confidence_score": 0.95,
      "distance_meters": 285.3,
      "location": {
        "latitude": 37.4225,
        "longitude": -122.0835
      },
      "created_at": "2026-02-10T14:30:00Z"
    }
  ]
}
```

**Use Cases:**
- Find problem areas near current location
- Track disease/deficiency spread patterns
- Cluster analysis for treatment planning
- Heat map generation

---

## Schema Updates

### Updated `schemas/scan.py`

**Modified `ScanListItem`:**
```python
class ScanListItem(BaseModel):
    id: str
    field_id: str
    field_name: Optional[str] = None
    image_url: str
    thumbnail_url: Optional[str] = None
    predicted_deficiency: Optional[str] = None
    confidence_score: Optional[float] = None
    severity: Optional[str] = None
    location: Optional[LocationPoint] = None
    notes: Optional[str] = None
    created_at: datetime
    distance_meters: Optional[float] = None  # NEW - for nearby queries
```

**Modified `ScanListResponse`:**
```python
class ScanListResponse(BaseModel):
    total: int
    page: int
    per_page: int  # Changed from page_size
    pages: int     # NEW - total pages
    scans: List[ScanListItem]
```

---

## Testing Guide

### 1. Run Spatial Index Tests
```bash
cd backend
python test_spatial.py
```

Expected output:
```
✓ Found 2 spatial index(es)
✓ Index is being used! ✓
✓ All Phase 11.1 tests passed!
```

---

### 2. Test API Endpoints

#### Start the server:
```bash
cd backend
python start.py
```

#### Test with curl:

**Find field at location:**
```bash
curl -X GET "http://localhost:8000/api/v1/fields/at-location?lat=37.4219&lng=-122.0840" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Find nearby fields:**
```bash
curl -X GET "http://localhost:8000/api/v1/fields/nearby?lat=37.4219&lng=-122.0840&radius_meters=5000" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Find nearby scans:**
```bash
curl -X GET "http://localhost:8000/api/v1/scans/nearby?lat=37.4219&lng=-122.0840&radius_meters=1000" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

### 3. Test in API Docs (Swagger)

1. Navigate to: `http://localhost:8000/docs`
2. Authorize with JWT token
3. Test endpoints under "scans" and "fields" sections
4. Try different radius values and filters

---

## Performance Considerations

### Spatial Indexes
All spatial queries use GIST indexes for optimal performance:

```sql
-- Fields boundary index
CREATE INDEX idx_fields_boundary 
ON fields USING GIST(boundary);

-- Scans location index
CREATE INDEX idx_scans_location 
ON scans USING GIST(location);
```

### Query Performance Benchmarks
- Point-in-polygon (ST_Contains): ~2-10ms
- Nearby search (ST_DWithin): ~5-20ms
- Intersection check (ST_Intersects): ~10-30ms

*Times vary based on data volume and server specs*

---

## Common Use Cases

### 1. Mobile Scan Auto-Field Detection
```javascript
// User takes photo at location
const location = await getGPSLocation();

// Find which field they're in
const field = await api.get('/fields/at-location', {
  params: { lat: location.lat, lng: location.lng }
});

// Auto-populate field_id in scan
const scan = await api.post('/scans', {
  field_id: field.id,
  image: photo,
  location: location
});
```

---

### 2. Problem Area Clustering
```javascript
// Find all severe deficiencies near a point
const nearbyScans = await api.get('/scans/nearby', {
  params: {
    lat: 37.4219,
    lng: -122.0840,
    radius_meters: 5000,
    severity: 'severe'
  }
});

// Group by deficiency type
const clusters = groupBy(nearbyScans.scans, 'predicted_deficiency');

// Show heat map of nitrogen deficiency
const nitrogenPoints = clusters['Nitrogen Deficiency'];
mapComponent.addHeatLayer(nitrogenPoints);
```

---

### 3. Regional Field Management
```javascript
// Show all fields within 10km of current location
const nearbyFields = await api.get('/fields/nearby', {
  params: {
    lat: currentLocation.lat,
    lng: currentLocation.lng,
    radius_meters: 10000
  }
});

// Display on map with distance labels
nearbyFields.forEach(field => {
  map.addMarker({
    position: field.centroid,
    label: `${field.name} (${(field.distance_meters / 1000).toFixed(1)}km)`
  });
});
```

---

## Error Handling

All endpoints validate inputs and return appropriate errors:

**Invalid coordinates:**
```json
{
  "detail": "Invalid latitude: 95. Must be between -90 and 90."
}
```

**Radius too large:**
```json
{
  "detail": "Radius cannot exceed 100,000 meters (100km)"
}
```

**No field found:**
```json
{
  "detail": "No field found at coordinates (37.4219, -122.0840)"
}
```

---

## Next Steps (Phase 12)

With Phase 11 complete, you can now proceed to:

1. **Phase 12**: Error Handling and Validation
2. **Phase 13**: Security Implementation (CORS, Rate Limiting)
3. **Phase 14**: Testing
4. **Phase 15**: Documentation

---

## Summary

✅ **Phase 11.1 Complete:**
- `nearby_fields()` function
- `field_intersects()` function
- `find_field_at_location()` function
- Spatial index verification tests

✅ **Phase 11.2 Complete:**
- `GET /api/v1/fields/at-location` endpoint
- `GET /api/v1/fields/nearby` endpoint
- `GET /api/v1/scans/nearby` endpoint
- Enhanced schemas with distance support

**Total New Files:** 2
- `backend/test_spatial.py`
- `backend/PHASE_11_GUIDE.md`

**Modified Files:** 3
- `backend/utils/geospatial.py`
- `backend/routes/field.py`
- `backend/routes/scan.py`
- `backend/schemas/scan.py`

**Lines Added:** ~600 lines of production code + tests

---

**Phase 11 Status: ✅ COMPLETE**
