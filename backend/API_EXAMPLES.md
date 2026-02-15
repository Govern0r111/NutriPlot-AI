# NutriPlot AI - API Usage Examples

Complete guide with practical examples for all API endpoints.

## Table of Contents
- [Authentication](#authentication)
- [Field Management](#field-management)
- [Scan Management](#scan-management)
- [Prescription Generation](#prescription-generation)
- [Error Handling](#error-handling)

---

## Authentication

### 1. Register New User

**Endpoint:** `POST /api/v1/auth/register`

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "farmer@example.com",
    "password": "secure123",
    "full_name": "John Farmer"
  }'
```

**Response (201):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "farmer@example.com",
    "full_name": "John Farmer",
    "created_at": "2024-01-15T14:30:00Z"
  }
}
```

**Python Example:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/auth/register",
    json={
        "email": "farmer@example.com",
        "password": "secure123",
        "full_name": "John Farmer"
    }
)

data = response.json()
access_token = data["access_token"]
print(f"Registered! Token: {access_token[:20]}...")
```

### 2. Login

**Endpoint:** `POST /api/v1/auth/login`

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "farmer@example.com",
    "password": "secure123"
  }'
```

**JavaScript/Fetch Example:**
```javascript
const response = await fetch('http://localhost:8000/api/v1/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    email: 'farmer@example.com',
    password: 'secure123'
  })
});

const data = await response.json();
const accessToken = data.access_token;

// Store token for subsequent requests
localStorage.setItem('accessToken', accessToken);
```

### 3. Get Current User

**Endpoint:** `GET /api/v1/auth/me`

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Python Example with Authentication:**
```python
import requests

headers = {
    "Authorization": f"Bearer {access_token}"
}

response = requests.get(
    "http://localhost:8000/api/v1/auth/me",
    headers=headers
)

user = response.json()
print(f"Logged in as: {user['email']}")
```

---

## Field Management

### 4. Create New Field

**Endpoint:** `POST /api/v1/fields`

```bash
curl -X POST "http://localhost:8000/api/v1/fields" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

**Response (201):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "660e8400-e29b-41d4-a716-446655440000",
  "name": "North Field",
  "crop_type": "Corn",
  "soil_type": "Clay Loam",
  "description": "Main production field",
  "area_acres": 25.5,
  "area_hectares": 10.32,
  "boundary": {
    "type": "Polygon",
    "coordinates": [[
      [-122.084, 37.422],
      [-122.083, 37.422],
      [-122.083, 37.421],
      [-122.084, 37.421],
      [-122.084, 37.422]
    ]]
  },
  "created_at": "2024-01-15T14:30:00Z",
  "updated_at": "2024-01-15T14:30:00Z",
  "scan_count": 0
}
```

**Python Example:**
```python
import requests

headers = {"Authorization": f"Bearer {access_token}"}

field_data = {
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
}

response = requests.post(
    "http://localhost:8000/api/v1/fields",
    headers=headers,
    json=field_data
)

field = response.json()
field_id = field["id"]
print(f"Created field: {field['name']} ({field['area_acres']} acres)")
```

### 5. List All Fields

**Endpoint:** `GET /api/v1/fields`

```bash
# Basic list
curl -X GET "http://localhost:8000/api/v1/fields" \
  -H "Authorization: Bearer YOUR_TOKEN"

# With pagination
curl -X GET "http://localhost:8000/api/v1/fields?page=1&page_size=10" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by crop type
curl -X GET "http://localhost:8000/api/v1/fields?crop_type=Corn" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Python Example:**
```python
# Get all fields
response = requests.get(
    "http://localhost:8000/api/v1/fields",
    headers=headers,
    params={"page": 1, "page_size": 20}
)

fields_data = response.json()
print(f"Total fields: {fields_data['total']}")

for field in fields_data['fields']:
    print(f"- {field['name']}: {field['area_acres']} acres, {field['scan_count']} scans")
```

### 6. Update Field

**Endpoint:** `PATCH /api/v1/fields/{field_id}`

```bash
curl -X PATCH "http://localhost:8000/api/v1/fields/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "crop_type": "Wheat",
    "notes": "Rotated crop for 2024 season"
  }'
```

### 7. Delete Field

**Endpoint:** `DELETE /api/v1/fields/{field_id}`

```bash
curl -X DELETE "http://localhost:8000/api/v1/fields/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Scan Management

### 8. Upload Leaf Scan

**Endpoint:** `POST /api/v1/scans`

```bash
curl -X POST "http://localhost:8000/api/v1/scans" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "field_id=550e8400-e29b-41d4-a716-446655440000" \
  -F "image=@/path/to/leaf_image.jpg" \
  -F "latitude=37.4219" \
  -F "longitude=-122.0840" \
  -F "notes=Yellow spots on leaves"
```

**Response (201):**
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "field_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "660e8400-e29b-41d4-a716-446655440000",
  "image_url": "https://storage.supabase.co/leaf-scans/user123/image.jpg",
  "thumbnail_url": "https://storage.supabase.co/thumbnails/user123/thumb.jpg",
  "location": {
    "lat": 37.4219,
    "lng": -122.0840
  },
  "deficiency_detected": "Nitrogen Deficiency",
  "confidence_score": 0.92,
  "severity": "moderate",
  "model_version": "1.0.0",
  "processing_time_ms": 450,
  "created_at": "2024-01-15T14:30:00Z",
  "field_name": "North Field",
  "crop_type": "Corn"
}
```

**Python Example:**
```python
import requests

headers = {"Authorization": f"Bearer {access_token}"}

# Upload image file
with open("leaf_image.jpg", "rb") as image_file:
    files = {"image": image_file}
    data = {
        "field_id": field_id,
        "latitude": 37.4219,
        "longitude": -122.0840,
        "notes": "Yellow spots on leaves"
    }
    
    response = requests.post(
        "http://localhost:8000/api/v1/scans",
        headers=headers,
        files=files,
        data=data
    )

scan = response.json()
print(f"Detected: {scan['deficiency_detected']} ({scan['confidence_score']:.0%} confidence)")
print(f"Severity: {scan['severity']}")
```

**JavaScript/FormData Example:**
```javascript
const formData = new FormData();
formData.append('field_id', fieldId);
formData.append('image', imageFile); // File from <input type="file">
formData.append('latitude', '37.4219');
formData.append('longitude', '-122.0840');
formData.append('notes', 'Yellow spots on leaves');

const response = await fetch('http://localhost:8000/api/v1/scans', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`
  },
  body: formData
});

const scan = await response.json();
console.log(`Detected: ${scan.deficiency_detected}`);
```

### 9. List Scans

**Endpoint:** `GET /api/v1/scans`

```bash
# All scans
curl -X GET "http://localhost:8000/api/v1/scans?page=1&page_size=10" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by field
curl -X GET "http://localhost:8000/api/v1/scans?field_id=550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by deficiency type
curl -X GET "http://localhost:8000/api/v1/scans?deficiency=Nitrogen%20Deficiency" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by severity and confidence
curl -X GET "http://localhost:8000/api/v1/scans?severity=moderate&min_confidence=0.8" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Python Example:**
```python
# Get scans for a specific field
response = requests.get(
    "http://localhost:8000/api/v1/scans",
    headers=headers,
    params={
        "field_id": field_id,
        "page": 1,
        "page_size": 20
    }
)

scans_data = response.json()
print(f"Total scans for field: {scans_data['total']}")

for scan in scans_data['scans']:
    print(f"- {scan['deficiency_detected']} ({scan['confidence_score']:.0%})")
```

### 10. Get Scan Statistics

**Endpoint:** `GET /api/v1/scans/statistics/summary`

```bash
curl -X GET "http://localhost:8000/api/v1/scans/statistics/summary" \
  -H "Authorization: Bearer YOUR_TOKEN"

# For specific field
curl -X GET "http://localhost:8000/api/v1/scans/statistics/summary?field_id=550e8400..." \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Prescription Generation

### 11. Generate Prescription

**Endpoint:** `GET /api/v1/prescriptions/{field_id}`

```bash
curl -X GET "http://localhost:8000/api/v1/prescriptions/550e8400-e29b-41d4-a716-446655440000" \
  -H "Authorization: Bearer YOUR_TOKEN"

# With options
curl -X GET "http://localhost:8000/api/v1/prescriptions/550e8400-e29b-41d4-a716-446655440000?include_cost=true&min_scans=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response (200):**
```json
{
  "prescription_id": "880e8400-e29b-41d4-a716-446655440000",
  "field_id": "550e8400-e29b-41d4-a716-446655440000",
  "field_name": "North Field",
  "field_area_acres": 25.5,
  "total_scans_analyzed": 25,
  "analysis_date": "2024-01-15T14:30:00Z",
  "deficiencies_detected": [
    {
      "deficiency_type": "Nitrogen Deficiency",
      "occurrence_count": 15,
      "percentage": 60.0,
      "avg_confidence": 0.88,
      "severity_distribution": {
        "mild": 3,
        "moderate": 8,
        "severe": 4
      }
    }
  ],
  "dominant_deficiency": "Nitrogen Deficiency",
  "overall_health_score": 65.0,
  "fertilizer_recommendations": [
    {
      "fertilizer_type": "Urea (46-0-0)",
      "nutrient": "Nitrogen",
      "application_rate_per_acre": 50.0,
      "total_quantity_kg": 1275.0,
      "estimated_cost_usd": 637.50
    }
  ],
  "application_timing": {
    "stage": "Vegetative Growth",
    "timing": "Apply immediately",
    "notes": "Split application recommended"
  },
  "total_estimated_cost": 637.50
}
```

**Python Example:**
```python
# Generate prescription for field
response = requests.get(
    f"http://localhost:8000/api/v1/prescriptions/{field_id}",
    headers=headers,
    params={"include_cost": True, "min_scans": 3}
)

prescription = response.json()

print(f"Field: {prescription['field_name']}")
print(f"Health Score: {prescription['overall_health_score']}/100")
print(f"Dominant Issue: {prescription['dominant_deficiency']}")
print(f"\nFertilizer Recommendations:")

for rec in prescription['fertilizer_recommendations']:
    print(f"- {rec['fertilizer_type']}")
    print(f"  Rate: {rec['application_rate_per_acre']} kg/acre")
    print(f"  Total: {rec['total_quantity_kg']} kg")
    print(f"  Cost: ${rec['estimated_cost_usd']:.2f}")

print(f"\nTotal Estimated Cost: ${prescription['total_estimated_cost']:.2f}")
```

### 12. List Available Fertilizers

**Endpoint:** `GET /api/v1/prescriptions/fertilizers/list`

```bash
curl -X GET "http://localhost:8000/api/v1/prescriptions/fertilizers/list" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Error Handling

### Common Error Responses

#### 400 - Validation Error
```json
{
  "error": "ValidationError",
  "message": "Invalid input data",
  "detail": {
    "field": "coordinates",
    "issue": "Polygon must have at least 3 points"
  }
}
```

#### 401 - Authentication Required
```json
{
  "error": "AuthenticationError",
  "message": "Authentication required",
  "detail": "Missing or invalid authorization token"
}
```

#### 404 - Not Found
```json
{
  "error": "NotFoundError",
  "message": "Resource not found",
  "detail": "Field with ID 550e8400-e29b-41d4-a716-446655440000 not found"
}
```

#### 429 - Rate Limit Exceeded
```json
{
  "error": "RateLimitExceeded",
  "message": "Rate limit exceeded",
  "detail": "10 per 1 minute"
}
```

**Python Error Handling:**
```python
import requests

try:
    response = requests.post(
        "http://localhost:8000/api/v1/scans",
        headers=headers,
        files=files,
        data=data
    )
    response.raise_for_status()  # Raises HTTPError for bad status
    
    scan = response.json()
    print(f"Success: {scan['deficiency_detected']}")
    
except requests.exceptions.HTTPError as e:
    error_data = e.response.json()
    print(f"Error {e.response.status_code}: {error_data['message']}")
    if 'detail' in error_data:
        print(f"Details: {error_data['detail']}")
        
except requests.exceptions.ConnectionError:
    print("Cannot connect to API server")
    
except requests.exceptions.Timeout:
    print("Request timed out")
```

---

## Complete Workflow Example

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Register and get token
response = requests.post(
    f"{BASE_URL}/api/v1/auth/register",
    json={
        "email": "farmer@example.com",
        "password": "secure123",
        "full_name": "John Farmer"
    }
)
access_token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {access_token}"}

# 2. Create a field
field_response = requests.post(
    f"{BASE_URL}/api/v1/fields",
    headers=headers,
    json={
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
)
field = field_response.json()
field_id = field["id"]
print(f"✓ Created field: {field['name']} ({field['area_acres']} acres)")

# 3. Upload multiple scans
for i in range(5):
    with open(f"sample_leaf_{i+1}.jpg", "rb") as image_file:
        scan_response = requests.post(
            f"{BASE_URL}/api/v1/scans",
            headers=headers,
            files={"image": image_file},
            data={
                "field_id": field_id,
                "latitude": 37.4219 + (i * 0.0001),
                "longitude": -122.0840 + (i * 0.0001)
            }
        )
        scan = scan_response.json()
        print(f"✓ Scan {i+1}: {scan['deficiency_detected']} ({scan['confidence_score']:.0%})")

# 4. Get prescription
prescription_response = requests.get(
    f"{BASE_URL}/api/v1/prescriptions/{field_id}",
    headers=headers
)
prescription = prescription_response.json()

print(f"\n📋 Prescription Summary:")
print(f"Health Score: {prescription['overall_health_score']}/100")
print(f"Dominant Issue: {prescription['dominant_deficiency']}")
print(f"Total Cost: ${prescription['total_estimated_cost']:.2f}")
```

---

## Rate Limiting Guidelines

- **Authentication** (register/login): 5-10 requests/minute
- **Scan Upload**: 10 requests/minute (resource-intensive)
- **Other endpoints**: 100 requests/minute

**Handling Rate Limits:**
```python
import time

def make_api_call_with_retry(url, **kwargs):
    max_retries = 3
    retry_delay = 60  # seconds
    
    for attempt in range(max_retries):
        response = requests.get(url, **kwargs)
        
        if response.status_code == 429:
            print(f"Rate limited, waiting {retry_delay}s...")
            time.sleep(retry_delay)
            continue
            
        return response
    
    raise Exception("Max retries exceeded")
```

---

For more information, visit the interactive API documentation at:
- **SwaggerUI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
