"""
Common Schemas
Shared Pydantic models used across the application
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime


class PaginationParams(BaseModel):
    """Query parameters for pagination"""
    page: int = Field(1, ge=1, description="Page number (starts at 1)")
    page_size: int = Field(10, ge=1, le=100, description="Items per page (max 100)")
    
    @property
    def offset(self) -> int:
        """Calculate offset for database query"""
        return (self.page - 1) * self.page_size
    
    class Config:
        json_schema_extra = {
            "example": {
                "page": 1,
                "page_size": 10
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    detail: Optional[Any] = Field(None, description="Additional error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid input data",
                "detail": {"field": "coordinates", "issue": "Polygon must have at least 3 points"}
            }
        }


class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    message: str
    data: Optional[Any] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Operation completed successfully",
                "data": {"id": "550e8400-e29b-41d4-a716-446655440000"}
            }
        }


class DeleteResponse(BaseModel):
    """Response for delete operations"""
    success: bool = True
    message: str = "Resource deleted successfully"
    deleted_id: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Field deleted successfully",
                "deleted_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    service: str = Field(..., description="Service name")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: Optional[str] = None
    database: Optional[Dict[str, Any]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "service": "nutriplot-api",
                "timestamp": "2024-01-15T14:30:00Z",
                "version": "1.0.0",
                "database": {
                    "status": "connected",
                    "postgresql_version": "PostgreSQL 15.1"
                }
            }
        }


class GeoJSONGeometry(BaseModel):
    """GeoJSON geometry object"""
    type: str = Field(..., description="Geometry type (Point, Polygon, etc.)")
    coordinates: Any = Field(..., description="Coordinate array")
    
    class Config:
        json_schema_extra = {
            "example": {
                "type": "Polygon",
                "coordinates": [[
                    [-122.084, 37.422],
                    [-122.083, 37.422],
                    [-122.083, 37.421],
                    [-122.084, 37.421],
                    [-122.084, 37.422]
                ]]
            }
        }


class BulkOperationResponse(BaseModel):
    """Response for bulk operations"""
    total: int = Field(..., description="Total items processed")
    successful: int = Field(..., description="Successfully processed items")
    failed: int = Field(..., description="Failed items")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 10,
                "successful": 8,
                "failed": 2,
                "errors": [
                    {"index": 3, "error": "Invalid coordinates"},
                    {"index": 7, "error": "Duplicate field name"}
                ]
            }
        }


class SortParams(BaseModel):
    """Query parameters for sorting"""
    sort_by: str = Field("created_at", description="Field to sort by")
    sort_order: str = Field("desc", pattern="^(asc|desc)$", description="Sort order")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sort_by": "created_at",
                "sort_order": "desc"
            }
        }


class DateRangeFilter(BaseModel):
    """Date range filter parameters"""
    date_from: Optional[datetime] = Field(None, description="Start date (inclusive)")
    date_to: Optional[datetime] = Field(None, description="End date (inclusive)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "date_from": "2024-01-01T00:00:00Z",
                "date_to": "2024-01-31T23:59:59Z"
            }
        }
