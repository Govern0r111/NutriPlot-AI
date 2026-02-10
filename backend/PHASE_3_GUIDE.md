# Phase 3.1 & 3.2 Complete - Database Models Setup Guide

## 📋 Overview
Phase 3.1 and 3.2 are complete! You now have fully functional database models with PostGIS geospatial support for agricultural field management.

---

## ✅ What Was Created

### **Phase 3.1 - User Model**
- **File**: `backend/models/user.py`
- **Purpose**: Store user information (synced with Supabase Auth)
- **Features**:
  - UUID primary key matching Supabase auth.users.id
  - Email, full_name, avatar_url, role fields
  - Phone and location for additional user data
  - Relationships to fields and scans with cascade delete
  - Auto-timestamps (created_at, updated_at)
  - Serialization method (to_dict())

### **Phase 3.2 - Field Model**  
- **File**: `backend/models/field.py`
- **Purpose**: Agricultural field with geospatial boundaries
- **Features**:
  - PostGIS POLYGON geometry for field boundaries (SRID 4326 = WGS84)
  - Automatic area calculation (acres and hectares)
  - Crop type, soil type, and description
  - Soft delete capability
  - GeoJSON export for boundary
  - Centroid calculation
  - Scan count properties
  - Spatial index (GIST) for fast geospatial queries

### **Phase 3.3 - Scan Model** (Bonus!)
- **File**: `backend/models/scan.py`
- **Purpose**: Plant leaf scans with ML diagnosis
- **Features**:
  - Image and thumbnail URLs
  - GPS location as PostGIS POINT
  - ML detection results (deficiency, confidence, severity)
  - Processing metadata
  - Soft delete capability
  - Spatial index for location-based queries

### **Supporting Files**:
- `backend/models/base.py` - Reusable mixins (timestamps, soft delete)
- `backend/utils/geospatial.py` - Geospatial helper functions
- `backend/models/__init__.py` - Model exports

---

## 🗄️ Database Schema

### **Users Table**
```sql
users
├── id (UUID, PK)
├── email (VARCHAR, UNIQUE)
├── full_name (VARCHAR)
├── avatar_url (VARCHAR)
├── role (VARCHAR, default: 'user')
├── phone (VARCHAR)
├── location (VARCHAR)
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)

Indexes:
- PRIMARY KEY (id)
- UNIQUE (email)
- INDEX (email)
- INDEX (created_at)
```

### **Fields Table**
```sql
fields
├── id (UUID, PK)
├── user_id (UUID, FK → users.id) ON DELETE CASCADE
├── name (VARCHAR)
├── crop_type (VARCHAR)
├── soil_type (VARCHAR)
├── description (TEXT)
├── boundary (GEOMETRY POLYGON, SRID 4326) ⭐ PostGIS
├── area_acres (FLOAT)
├── area_hectares (FLOAT)
├── notes (TEXT)
├── created_at (TIMESTAMP)
├── updated_at (TIMESTAMP)
└── deleted_at (TIMESTAMP)

Indexes:
- PRIMARY KEY (id)
- INDEX (user_id)
- GIST INDEX (boundary) ⭐ Spatial index
- INDEX (deleted_at)
- INDEX (crop_type)
- INDEX (created_at)
```

### **Scans Table**
```sql
scans
├── id (UUID, PK)
├── field_id (UUID, FK → fields.id) ON DELETE CASCADE
├── user_id (UUID, FK → users.id) ON DELETE CASCADE
├── image_url (VARCHAR)
├── thumbnail_url (VARCHAR)
├── location (GEOMETRY POINT,  SRID 4326) ⭐ PostGIS
├── deficiency_detected (VARCHAR)
├── confidence_score (FLOAT)
├── severity (VARCHAR)
├── model_version (VARCHAR)
├── processing_time_ms (INTEGER)
├── created_at (TIMESTAMP)
├── updated_at (TIMESTAMP)
└── deleted_at (TIMESTAMP)

Indexes:
- PRIMARY KEY (id)
- INDEX (field_id)
- INDEX (user_id)
- GIST INDEX (location) ⭐ Spatial index
- INDEX (created_at)
- INDEX (deficiency_detected)
- INDEX (deleted_at)
```

---

## 🚀 Step-by-Step Setup Guide

### **Step 1: Set Up Database**

If using **Supabase**:
1. Go to Supabase Dashboard → Database
2. Your PostgreSQL database is already running
3. PostGIS is already enabled ✅
4. Copy connection string from **Settings → Database**
5. Update `.env` file:
   ```env
   DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
   ```

If using **Local PostgreSQL**:
```bash
# Install PostgreSQL with PostGIS
# For Windows: Download from postgresql.org

# Enable PostGIS extension
psql -U postgres
CREATE DATABASE nutriplot;
\c nutriplot
CREATE EXTENSION postgis;
```

---

### **Step 2: Update Environment Variables**

Edit `backend/.env`:
```env
# Database (Required)
DATABASE_URL=postgresql://user:password@localhost:5432/nutriplot

# Or use Supabase PostgreSQL
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres

# Other settings
SUPABASE_URL=https://[PROJECT].supabase.co
SUPABASE_KEY=your-anon-key
```

---

### **Step 3: Test Database Connection**

```powershell
cd "NutriPlot-AI-main\backend"
python test_db.py
```

Expected output:
```
✅ Database connection successful
✅ PostGIS version: 3.x.x
✅ Session created successfully
✅ All database tests passed!
```

---

### **Step 4: Create Database Tables**

Update `backend/main.py` to initialize tables on startup:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting NutriPlot AI API...")
    
    if test_db_connection():
        logger.info("✅ Database connection verified")
    
    # ⭐ Uncomment this to create tables
    await init_db()
    
    yield
    
    # Shutdown
    await close_db()
```

Or create tables manually:
```powershell
python -c "from utils.database import init_db; import asyncio; asyncio.run(init_db())"
```

---

### **Step 5: Verify Tables Created**

Check that tables were created:

```sql
-- In Supabase SQL Editor or psql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public';

-- Should show: users, fields, scans
```

Check PostGIS columns:
```sql
SELECT f_table_name, f_geometry_column, srid, type 
FROM geometry_columns;

-- Should show:
-- fields | boundary | 4326 | POLYGON
-- scans  | location | 4326 | POINT
```

---

### **Step 6: Test Models**

Create a test script `backend/test_models.py`:

```python
import asyncio
from utils.database import DatabaseSession
from models import User, Field, Scan
from utils.geospatial import coordinates_to_geometry

async def test_models():
    with DatabaseSession() as db:
        # Create test user
        user = User(
            id="test-user-123",
            email="test@example.com",
            full_name="Test User"
        )
        db.add(user)
        db.commit()
        
        # Create test field
        coords = [
            [-122.4, 37.8],
            [-122.3, 37.8],
            [-122.3, 37.7],
            [-122.4, 37.7],
            [-122.4, 37.8]  # Closed polygon
        ]
        
        field = Field(
            user_id=user.id,
            name="Test Farm",
            crop_type="Corn",
            boundary=coordinates_to_geometry(coords)
        )
        db.add(field)
        db.commit()
        
        print(f"✅ Created field: {field.name}")
        print(f"   Boundary: {field.get_boundary_geojson()}")
        
        # Query fields
        fields = db.query(Field).filter_by(user_id=user.id).all()
        print(f"✅ Found {len(fields)} fields")

if __name__ == "__main__":
    asyncio.run(test_models())
```

Run:
```powershell
python test_models.py
```

---

## 🔧 Using the Models

### **Create a Field**
```python
from utils.database import DatabaseSession
from models import Field
from utils.geospatial import coordinates_to_geometry, calculate_area_postgis

# Coordinates: [[lng, lat], [lng, lat], ...]
coordinates = [
    [-122.084, 37.422],
    [-122.083, 37.422],
    [-122.083, 37.421],
    [-122.084, 37.421],
    [-122.084, 37.422]
]

with DatabaseSession() as db:
    # Create geometry
    geom = coordinates_to_geometry(coordinates)
    
    # Create field
    field = Field(
        user_id="user-uuid",
        name="North Field",
        crop_type="Wheat",
        soil_type="Clay",
        boundary=geom
    )
    
    db.add(field)
    db.flush()  # Get the geometry for area calculation
    
    # Calculate area using PostGIS
    from utils.geospatial import coordinates_to_wkt
    wkt = coordinates_to_wkt(coordinates)
    area = calculate_area_postgis(db, wkt)
    
    field.area_acres = area['acres']
    field.area_hectares = area['hectares']
    
    db.commit()
    
    print(f"Created field: {field.to_dict()}")
```

### **Query Fields Spatially**
```python
# Find field at specific location
from sqlalchemy import text

lat, lng = 37.422, -122.084

query = text("""
    SELECT f.* 
    FROM fields f
    WHERE ST_Contains(
        f.boundary,
        ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)
    )
    AND deleted_at IS NULL
""")

result = db.execute(query, {'lng': lng, 'lat': lat})
```

### **Create a Scan**
```python
from models import Scan
from utils.geospatial import point_to_geometry

scan = Scan(
    field_id="field-uuid",
    user_id="user-uuid",
    image_url="https://storage/image.jpg",
    thumbnail_url="https://storage/thumb.jpg",
    location=point_to_geometry(37.422, -122.084),
    deficiency_detected="Nitrogen Deficiency",
    confidence_score=0.92,
    severity="moderate",
    model_version="1.0.0",
    processing_time_ms=450
)

db.add(scan)
db.commit()
```

---

## 🛠️ Utility Functions Available

From `utils/geospatial.py`:

```python
from utils.geospatial import (
    validate_polygon,           # Validate coordinate array
    coordinates_to_geometry,    # Convert coords to PostGIS
    point_to_geometry,         # Create POINT geometry
    calculate_area_postgis,    # Accurate area calculation
    point_in_polygon,          # Check if point in polygon
    find_nearby_points         # Find scans/fields nearby
)

# Example: Validate polygon
is_valid, message = validate_polygon(coordinates)
if not is_valid:
    print(f"Invalid polygon: {message}")
```

---

## 📊 Next Steps

✅ **Phase 3 Complete!** You now have:
- User, Field, and Scan models
- PostGIS geospatial support
- Soft delete capability
- Helper functions for geospatial operations

### **Ready for Phase 4: Pydantic Schemas**

Phase 4 will create:
- Field schemas (FieldCreate, FieldUpdate, FieldResponse)
- Scan schemas (ScanCreate, ScanResponse)
- Validation for coordinates and polygons
- Pagination schemas

**Want to continue with Phase 4?** 🚀

---

## 🔍 Troubleshooting

### "PostGIS extension not found"
```sql
-- Run in SQL editor
CREATE EXTENSION IF NOT EXISTS postgis;
SELECT PostGIS_Version();
```

### "Invalid geometry"
- Ensure coordinates are [lng, lat] not [lat, lng]
- Check polygon is closed (first point = last point)
- Validate with `validate_polygon()` function

### "Table already exists"
- Drop tables: `DROP TABLE scans, fields, users CASCADE;`
- Or use Alembic migrations (Phase 17)

---

##Summary

**Phase 3.1 & 3.2 COMPLETE!** ✅
- Database models ready
- PostGIS configured
- Geospatial utilities available
- Ready to build API endpoints!
