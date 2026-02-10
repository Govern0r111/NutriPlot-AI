"""
Field Routes - API Endpoints for Field Management

This module provides REST API endpoints for:
- Creating fields with geospatial boundaries
- Retrieving field lists with pagination
- Getting individual field details
- Updating field information
- Soft deleting fields
- Field statistics
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from schemas.field import (
    FieldCreate,
    FieldUpdate,
    FieldResponse,
    FieldListItem,
    FieldListResponse,
    FieldStatistics
)
from schemas.common import (
    PaginationParams,
    SuccessResponse,
    DeleteResponse,
    ErrorResponse
)
from services.field_service import FieldService
from utils.database import get_db
from utils.auth_middleware import get_current_user
from models import User


# Create router
router = APIRouter(
    prefix="/api/v1/fields",
    tags=["fields"]
)


@router.post(
    "",
    response_model=FieldResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new field",
    description="Create a new agricultural field with geospatial boundary. "
                "Automatically calculates area using PostGIS."
)
async def create_field(
    field_data: FieldCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new field with the following:
    
    - **name**: Field name (required)
    - **crop_type**: Type of crop being grown
    - **soil_type**: Soil classification
    - **coordinates**: Array of [longitude, latitude] pairs forming a polygon
    
    The API will:
    - Validate polygon geometry (min 3 points, no self-intersection)
    - Auto-close polygon if needed
    - Calculate area in acres and hectares using PostGIS
    - Store boundary as PostGIS POLYGON
    
    Returns the created field with calculated area and GeoJSON boundary.
    """
    try:
        # Create field using service
        field = FieldService.create_field(
            db=db,
            field_data=field_data,
            user_id=current_user.id
        )
        
        # Convert to response format with GeoJSON
        response_data = FieldService.field_to_response(field)
        
        return FieldResponse(**response_data)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create field: {str(e)}"
        )


@router.get(
    "",
    response_model=FieldListResponse,
    summary="List user's fields",
    description="Get paginated list of fields belonging to the authenticated user. "
                "Excludes soft-deleted fields."
)
async def list_fields(
    pagination: PaginationParams = Depends(),
    crop_type: Optional[str] = Query(None, description="Filter by crop type"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a paginated list of fields with optional filtering:
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 10, max: 100)
    - **crop_type**: Optional filter by crop type
    
    Returns:
    - Total count of fields
    - Pagination info
    - List of fields with GeoJSON boundaries
    """
    try:
        # Get fields from service
        fields, total = FieldService.get_fields(
            db=db,
            user_id=current_user.id,
            pagination=pagination,
            crop_type=crop_type
        )
        
        # Convert to list items
        field_items = [
            FieldListItem(**FieldService.field_to_response(field))
            for field in fields
        ]
        
        return FieldListResponse(
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            fields=field_items
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve fields: {str(e)}"
        )


@router.get(
    "/{field_id}",
    response_model=FieldResponse,
    summary="Get field by ID",
    description="Retrieve detailed information about a specific field. "
                "User must own the field."
)
async def get_field(
    field_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a specific field:
    
    - **field_id**: UUID of the field
    
    Returns complete field data including:
    - Field metadata (name, crop, soil type)
    - GeoJSON boundary
    - Calculated area (acres and hectares)
    - Center point coordinates
    - Scan count
    - Timestamps
    
    Returns 404 if field not found or doesn't belong to user.
    """
    # Get field with ownership check
    field = FieldService.get_field_by_id(
        db=db,
        field_id=field_id,
        user_id=current_user.id
    )
    
    if not field:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Field with ID {field_id} not found"
        )
    
    # Convert to response
    response_data = FieldService.field_to_response(field)
    return FieldResponse(**response_data)


@router.patch(
    "/{field_id}",
    response_model=FieldResponse,
    summary="Update field",
    description="Update field information. All fields are optional. "
                "Updating coordinates will recalculate area."
)
async def update_field(
    field_id: str,
    field_update: FieldUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update field information (partial update):
    
    - **name**: Update field name
    - **crop_type**: Update crop type
    - **soil_type**: Update soil type
    - **coordinates**: Update boundary (will recalculate area)
    - **description**: Update description
    - **notes**: Update notes
    
    Only include fields you want to update.
    
    Returns updated field with recalculated values if boundary changed.
    Returns 404 if field not found or doesn't belong to user.
    """
    try:
        # Update field using service
        field = FieldService.update_field(
            db=db,
            field_id=field_id,
            user_id=current_user.id,
            field_update=field_update
        )
        
        if not field:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Field with ID {field_id} not found"
            )
        
        # Convert to response
        response_data = FieldService.field_to_response(field)
        return FieldResponse(**response_data)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update field: {str(e)}"
        )


@router.delete(
    "/{field_id}",
    response_model=DeleteResponse,
    summary="Delete field",
    description="Soft delete a field. Sets deleted_at timestamp. "
                "Field can be restored later if needed."
)
async def delete_field(
    field_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Soft delete a field:
    
    - **field_id**: UUID of the field to delete
    
    This operation:
    - Sets deleted_at timestamp (soft delete)
    - Field no longer appears in listings
    - Associated scans are also soft deleted
    - Can be restored by clearing deleted_at
    
    Returns 404 if field not found or doesn't belong to user.
    """
    # Delete field using service
    success = FieldService.delete_field(
        db=db,
        field_id=field_id,
        user_id=current_user.id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Field with ID {field_id} not found"
        )
    
    return DeleteResponse(
        message="Field deleted successfully",
        deleted_id=field_id
    )


@router.get(
    "/statistics/summary",
    response_model=FieldStatistics,
    summary="Get field statistics",
    description="Get statistical summary of user's fields including "
                "total count, area, and crop breakdown."
)
async def get_field_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get statistical summary of all fields:
    
    Returns:
    - **total_fields**: Total number of fields
    - **total_area_acres**: Combined area in acres
    - **total_area_hectares**: Combined area in hectares
    - **average_field_size_acres**: Average field size
    - **crops**: Breakdown by crop type
    
    Useful for dashboard displays and analytics.
    """
    stats = FieldService.get_field_statistics(
        db=db,
        user_id=current_user.id
    )
    
    return stats
