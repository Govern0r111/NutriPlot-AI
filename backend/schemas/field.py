"""
Field Schemas
Pydantic models for field request/response validation
"""
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any
from datetime import datetime


class CoordinatePair(BaseModel):
    """Single coordinate pair [longitude, latitude]"""
    lng: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")
    lat: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    
    def to_list(self) -> List[float]:
        """Convert to [lng, lat] list"""
        return [self.lng, self.lat]


class FieldBase(BaseModel):
    """Base field schema with common attributes"""
    name: str = Field(..., min_length=1, max_length=255, description="Field name")
    crop_type: Optional[str] = Field(None, max_length=100, description="Type of crop planted")
    soil_type: Optional[str] = Field(None, max_length=100, description="Soil classification")
    description: Optional[str] = Field(None, max_length=1000, description="Field description")
    notes: Optional[str] = Field(None, max_length=2000, description="Additional notes")


class FieldCreate(FieldBase):
    """
    Schema for creating a new field
    
    Requires field boundary as array of coordinate pairs
    Coordinates must form a valid closed polygon
    """
    coordinates: Optional[List[List[float]]] = Field(
        None,
        min_length=3,
        description="Array of [lng, lat] coordinate pairs forming polygon boundary (optional)"
    )
    
    @field_validator('coordinates')
    @classmethod
    def validate_coordinates(cls, v):
        """Validate coordinate array"""
        if v is None:
            return v
        if len(v) < 3:
            raise ValueError("Polygon must have at least 3 points")
        
        # Validate each coordinate pair
        for i, coord in enumerate(v):
            if len(coord) != 2:
                raise ValueError(f"Coordinate at index {i} must be [lng, lat] pair")
            
            lng, lat = coord
            
            # Validate longitude range
            if not -180 <= lng <= 180:
                raise ValueError(f"Longitude {lng} at index {i} out of range (-180 to 180)")
            
            # Validate latitude range
            if not -90 <= lat <= 90:
                raise ValueError(f"Latitude {lat} at index {i} out of range (-90 to 90)")
        
        # Auto-close polygon if not closed
        if v[0] != v[-1]:
            v.append(v[0])
        
        return v
    
    @model_validator(mode='after')
    def validate_polygon(self):
        """Additional polygon validation"""
        if self.coordinates is None:
            return self
        from shapely.geometry import Polygon
        from shapely.validation import explain_validity
        
        try:
            poly = Polygon(self.coordinates)
            
            # Check if valid geometry
            if not poly.is_valid:
                reason = explain_validity(poly)
                raise ValueError(f"Invalid polygon: {reason}")
            
            # Check for self-intersection
            if not poly.is_simple:
                raise ValueError("Polygon contains self-intersections")
            
            # Check minimum area (prevents tiny polygons)
            if poly.area < 1e-10:
                raise ValueError("Polygon area too small")
                
        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"Error validating polygon geometry: {str(e)}")
        
        return self
    
    class Config:
        json_schema_extra = {
            "example": {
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
        }


class FieldUpdate(BaseModel):
    """
    Schema for updating an existing field
    
    All fields are optional for partial updates
    """
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    crop_type: Optional[str] = Field(None, max_length=100)
    soil_type: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    notes: Optional[str] = Field(None, max_length=2000)
    coordinates: Optional[List[List[float]]] = Field(
        None,
        description="Updated boundary coordinates (optional)"
    )
    
    @field_validator('coordinates')
    @classmethod
    def validate_coordinates(cls, v):
        """Validate coordinates if provided"""
        if v is None:
            return v
        
        if len(v) < 3:
            raise ValueError("Polygon must have at least 3 points")
        
        for i, coord in enumerate(v):
            if len(coord) != 2:
                raise ValueError(f"Coordinate at index {i} must be [lng, lat] pair")
            
            lng, lat = coord
            if not -180 <= lng <= 180:
                raise ValueError(f"Longitude {lng} out of range")
            if not -90 <= lat <= 90:
                raise ValueError(f"Latitude {lat} out of range")
        
        # Auto-close if needed
        if v[0] != v[-1]:
            v.append(v[0])
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "North Field - Updated",
                "crop_type": "Wheat"
            }
        }


class FieldResponse(FieldBase):
    """
    Schema for field response
    
    Includes all field data plus calculated values
    """
    id: str
    user_id: str
    area_acres: Optional[float] = Field(None, description="Field area in acres")
    area_hectares: Optional[float] = Field(None, description="Field area in hectares")
    boundary: Optional[Dict[str, Any]] = Field(None, description="GeoJSON boundary")
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    
    # Computed fields
    scan_count: Optional[int] = Field(None, description="Total number of scans")
    field_image_url: Optional[str] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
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
                "created_at": "2024-01-01T12:00:00Z",
                "updated_at": "2024-01-01T12:00:00Z",
                "scan_count": 5
            }
        }


class FieldListItem(BaseModel):
    """
    Simplified field schema for list responses
    
    Excludes heavy data like full boundary coordinates
    """
    id: str
    name: str
    crop_type: Optional[str] = None
    area_acres: Optional[float] = None
    area_hectares: Optional[float] = None
    scan_count: Optional[int] = 0
    field_image_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class FieldListResponse(BaseModel):
    """
    Paginated list of fields
    """
    total: int = Field(..., description="Total number of fields")
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, le=100, description="Items per page")
    fields: List[FieldListItem] = Field(..., description="Array of fields")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 10,
                "page": 1,
                "page_size": 10,
                "fields": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "name": "North Field",
                        "crop_type": "Corn",
                        "area_acres": 25.5,
                        "area_hectares": 10.32,
                        "scan_count": 5,
                        "created_at": "2024-01-01T12:00:00Z"
                    }
                ]
            }
        }


class FieldCenterPoint(BaseModel):
    """Field center point coordinates"""
    lat: float = Field(..., description="Latitude of field center")
    lng: float = Field(..., description="Longitude of field center")


class FieldStatistics(BaseModel):
    """Field statistics and insights"""
    field_id: str
    total_scans: int
    scans_by_deficiency: Dict[str, int] = Field(
        default_factory=dict,
        description="Count of scans by deficiency type"
    )
    avg_confidence: Optional[float] = Field(None, description="Average confidence score")
    latest_scan_date: Optional[datetime] = None
    dominant_deficiency: Optional[str] = Field(None, description="Most common deficiency detected")
    
    class Config:
        json_schema_extra = {
            "example": {
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "total_scans": 15,
                "scans_by_deficiency": {
                    "Nitrogen Deficiency": 8,
                    "Potassium Deficiency": 5,
                    "Healthy": 2
                },
                "avg_confidence": 0.87,
                "latest_scan_date": "2024-01-15T14:30:00Z",
                "dominant_deficiency": "Nitrogen Deficiency"
            }
        }
