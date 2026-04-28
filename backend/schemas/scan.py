"""
Scan Schemas
Pydantic models for leaf scan request/response validation
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict
from datetime import datetime


class LocationPoint(BaseModel):
    """GPS location point"""

    lat: float = Field(..., ge=-90, le=90, description="Latitude (-90 to 90)")
    lng: float = Field(..., ge=-180, le=180, description="Longitude (-180 to 180)")

    class Config:
        json_schema_extra = {"example": {"lat": 37.4219, "lng": -122.0840}}


class ScanBase(BaseModel):
    """Base scan schema"""

    field_id: Optional[str] = Field(None, description="UUID of the field (optional)")


class ScanCreate(ScanBase):
    """
    Schema for creating a new scan

    Used when uploading a new leaf image for analysis
    Note: image file is uploaded separately as multipart/form-data
    """

    location: Optional[LocationPoint] = Field(
        None, description="GPS coordinates of scan location"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "location": {"lat": 37.4219, "lng": -122.0840},
            }
        }


class ScanUpdate(BaseModel):
    """Schema for updating scan metadata (rarely used)"""

    location: Optional[LocationPoint] = None


class FertilizerRecommendation(BaseModel):
    """Actionable fertilizer recommendation derived from ML diagnosis"""

    fertilizer: str = Field(..., description="Recommended fertilizer product(s)")
    dose: str = Field(..., description="Application rate (e.g. 40–60 kg N/ha)")
    application_method: str = Field(..., description="How to apply the fertilizer")
    timing: str = Field(..., description="When to apply")
    urgency: str = Field(..., description="Urgency level: none | low | medium | high")
    notes: str = Field(..., description="Additional agronomic notes")


class DiagnosisResult(BaseModel):
    """ML model diagnosis result"""

    deficiency: str = Field(..., description="Detected deficiency or 'Healthy'")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score (0-1)")
    severity: Optional[str] = Field(
        None, description="Severity level: mild, moderate, severe"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "deficiency": "Nitrogen Deficiency",
                "confidence": 0.92,
                "severity": "moderate",
            }
        }


class ScanResponse(ScanBase):
    """
    Schema for scan response

    Includes all scan data and ML analysis results
    """

    id: str
    user_id: str
    image_url: str = Field(..., description="URL to full-size scan image")
    thumbnail_url: Optional[str] = Field(None, description="URL to thumbnail image")
    location: Optional[LocationPoint] = None

    # ML Results
    deficiency_detected: Optional[str] = Field(
        None, description="Detected nutrient deficiency"
    )
    confidence_score: Optional[float] = Field(
        None, ge=0, le=1, description="Model confidence (0-1)"
    )
    severity: Optional[str] = Field(None, description="Deficiency severity")
    model_version: Optional[str] = Field(None, description="ML model version used")

    # Actionable recommendation derived from deficiency
    recommendation: Optional[FertilizerRecommendation] = Field(
        None, description="Fertilizer recommendation based on diagnosis"
    )

    # Metadata
    processing_time_ms: Optional[int] = Field(
        None, description="Processing time in milliseconds"
    )
    created_at: datetime
    updated_at: datetime

    # Related data (optional)
    field_name: Optional[str] = None
    crop_type: Optional[str] = None

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "770e8400-e29b-41d4-a716-446655440000",
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "660e8400-e29b-41d4-a716-446655440000",
                "image_url": "https://storage.example.com/scans/image.jpg",
                "thumbnail_url": "https://storage.example.com/thumbnails/thumb.jpg",
                "location": {"lat": 37.4219, "lng": -122.0840},
                "deficiency_detected": "Nitrogen Deficiency",
                "confidence_score": 0.92,
                "severity": "moderate",
                "model_version": "1.0.0",
                "processing_time_ms": 450,
                "created_at": "2024-01-15T14:30:00Z",
                "updated_at": "2024-01-15T14:30:00Z",
                "field_name": "North Field",
                "crop_type": "Corn",
            }
        }


class ScanListItem(BaseModel):
    """Simplified scan schema for list responses"""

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
    distance_meters: Optional[float] = Field(
        None, description="Distance from query point (for nearby queries)"
    )

    class Config:
        from_attributes = True


class ScanListResponse(BaseModel):
    """Paginated list of scans"""

    total: int = Field(..., description="Total number of scans")
    page: int = Field(..., ge=1, description="Current page number")
    per_page: int = Field(..., ge=1, le=100, description="Items per page")
    pages: int = Field(..., ge=0, description="Total number of pages")
    scans: List[ScanListItem] = Field(..., description="Array of scans")

    class Config:
        json_schema_extra = {
            "example": {
                "total": 25,
                "page": 1,
                "per_page": 10,
                "pages": 3,
                "scans": [
                    {
                        "id": "770e8400-e29b-41d4-a716-446655440000",
                        "field_id": "550e8400-e29b-41d4-a716-446655440000",
                        "field_name": "North Field",
                        "image_url": "https://storage.example.com/scans/image.jpg",
                        "thumbnail_url": "https://storage.example.com/thumbnails/thumb.jpg",
                        "deficiency_detected": "Nitrogen Deficiency",
                        "confidence_score": 0.92,
                        "severity": "moderate",
                        "created_at": "2024-01-15T14:30:00Z",
                    }
                ],
            }
        }


class ScanFilterParams(BaseModel):
    """Query parameters for filtering scans"""

    field_id: Optional[str] = Field(None, description="Filter by field ID")
    deficiency: Optional[str] = Field(None, description="Filter by deficiency type")
    min_confidence: Optional[float] = Field(
        None, ge=0, le=1, description="Minimum confidence score"
    )
    severity: Optional[str] = Field(None, description="Filter by severity level")
    start_date: Optional[datetime] = Field(
        None, description="Filter scans from this date"
    )
    end_date: Optional[datetime] = Field(
        None, description="Filter scans until this date"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "deficiency": "Nitrogen Deficiency",
                "min_confidence": 0.7,
                "severity": "moderate",
            }
        }


class ScanStatistics(BaseModel):
    """Aggregated scan statistics"""

    total_scans: int
    by_deficiency: Dict[str, int] = Field(
        default_factory=dict, description="Count of scans by deficiency type"
    )
    by_severity: Dict[str, int] = Field(
        default_factory=dict, description="Count of scans by severity level"
    )
    avg_confidence: float = Field(..., description="Average confidence score")
    latest_scan: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "total_scans": 50,
                "by_deficiency": {
                    "Nitrogen Deficiency": 20,
                    "Potassium Deficiency": 15,
                    "Phosphorus Deficiency": 10,
                    "Healthy": 5,
                },
                "by_severity": {"mild": 10, "moderate": 25, "severe": 15},
                "avg_confidence": 0.87,
                "latest_scan": "2024-01-15T14:30:00Z",
            }
        }
