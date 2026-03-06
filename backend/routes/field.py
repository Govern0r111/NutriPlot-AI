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
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from services.storage_service import StorageService
from config import settings
import json as _json
import logging

logger = logging.getLogger(__name__)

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
from utils.validators import (
    validate_field_name,
    validate_crop_type,
    validate_polygon_coordinates,
    sanitize_string
)
from utils.exceptions import ValidationError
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
    description="Create a new agricultural field. Accepts multipart/form-data. "
                "Boundary coordinates and field image are both optional."
)
async def create_field(
    name: str = Form(..., description="Field name"),
    crop_type: Optional[str] = Form(None, description="Type of crop planted"),
    soil_type: Optional[str] = Form(None, description="Soil classification"),
    description: Optional[str] = Form(None, description="Field description"),
    notes: Optional[str] = Form(None, description="Additional notes"),
    coordinates: Optional[str] = Form(None, description="JSON array of [lng, lat] pairs (optional)"),
    field_image: Optional[UploadFile] = File(None, description="Field overview image (optional)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new field via multipart form upload:

    - **name**: Field name (required)
    - **coordinates**: JSON string – array of [lng, lat] pairs (optional)
    - **field_image**: Image file showing the field (optional)
    - Other metadata fields: crop_type, soil_type, description, notes
    """
    # Parse optional coordinates JSON string
    coords_list = None
    if coordinates:
        try:
            coords_list = _json.loads(coordinates)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="coordinates must be a valid JSON array of [lng, lat] pairs"
            )

    # Build validated FieldCreate object
    try:
        field_data = FieldCreate(
            name=validate_field_name(name),
            crop_type=validate_crop_type(crop_type) if crop_type and crop_type.strip() else None,
            soil_type=sanitize_string(soil_type, max_length=50) if soil_type else None,
            description=description,
            notes=notes,
            coordinates=coords_list
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )

    # Validate polygon coordinates if provided
    if field_data.coordinates:
        field_data.coordinates = validate_polygon_coordinates(field_data.coordinates)

    # Create field in database
    field = FieldService.create_field(
        db=db,
        field_data=field_data,
        user_id=current_user.id
    )

    # Upload field image to storage if provided
    if field_image and field_image.filename:
        try:
            image_data = await field_image.read()
            _, public_url = await StorageService.upload_image(
                file_data=image_data,
                filename=field_image.filename,
                user_id=current_user.id,
                bucket_name=settings.STORAGE_BUCKET_FIELDS
            )
            field.field_image_url = public_url
            db.commit()
            db.refresh(field)
        except Exception as e:
            # Non-fatal: field is created, image upload failed
            logger.warning(f"Field image upload failed (field still created): {str(e)}")

    response_data = FieldService.field_to_response(field)
    return FieldResponse(**response_data)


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


# ============================================================================
# PHASE 11: GEOSPATIAL QUERY ENDPOINTS
# ============================================================================

@router.get(
    "/at-location",
    response_model=FieldResponse,
    summary="Find field at location",
    description="Find which field (if any) contains the given GPS coordinates."
)
async def get_field_at_location(
    lat: float,
    lng: float,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Find field containing a specific point location.
    
    Query Parameters:
    - **lat**: Latitude (-90 to 90)
    - **lng**: Longitude (-180 to 180)
    
    Returns:
    - Field object if coordinates fall within a field boundary
    - 404 if no field contains the point
    
    Use Case:
    - Determine which field a scan or event occurred in
    - Validate if coordinates are within user's managed fields
    """
    # Validate coordinates
    if not -90 <= lat <= 90:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid latitude: {lat}. Must be between -90 and 90."
        )
    if not -180 <= lng <= 180:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid longitude: {lng}. Must be between -180 and 180."
        )
    
    # Import geospatial utility
    from utils.geospatial import find_field_at_location
    
    # Find field containing this point (filtered by current user)
    field_data = find_field_at_location(
        db=db,
        lat=lat,
        lng=lng,
        user_id=current_user.id
    )
    
    if not field_data:
        raise HTTPException(
            status_code=404,
            detail=f"No field found at coordinates ({lat}, {lng})"
        )
    
    # Get full field object from database
    field = FieldService.get_field_by_id(
        db=db,
        field_id=field_data['id'],
        user_id=current_user.id
    )
    
    if not field:
        raise HTTPException(
            status_code=404,
            detail="Field not found"
        )
    
    return field


@router.get(
    "/nearby",
    response_model=List[FieldResponse],
    summary="Find nearby fields",
    description="Find all fields within specified radius of a location."
)
async def get_nearby_fields(
    lat: float,
    lng: float,
    radius_meters: float = 5000,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Find fields within a radius of given coordinates.
    
    Query Parameters:
    - **lat**: Center latitude (-90 to 90)
    - **lng**: Center longitude (-180 to 180)
    - **radius_meters**: Search radius in meters (default: 5000m = 5km)
    
    Returns:
    - List of fields ordered by distance from center point
    - Includes distance_meters for each field
    
    Use Cases:
    - Find fields near a specific location
    - Discover neighboring fields
    - Regional field analysis
    """
    # Validate coordinates
    if not -90 <= lat <= 90:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid latitude: {lat}. Must be between -90 and 90."
        )
    if not -180 <= lng <= 180:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid longitude: {lng}. Must be between -180 and 180."
        )
    
    # Validate radius
    if radius_meters <= 0:
        raise HTTPException(
            status_code=400,
            detail="Radius must be greater than 0"
        )
    if radius_meters > 100000:  # 100km max
        raise HTTPException(
            status_code=400,
            detail="Radius cannot exceed 100,000 meters (100km)"
        )
    
    # Import geospatial utility
    from utils.geospatial import nearby_fields
    
    # Find nearby fields
    fields_data = nearby_fields(
        db=db,
        lat=lat,
        lng=lng,
        radius_meters=radius_meters,
        user_id=current_user.id
    )
    
    # Get full field objects
    fields = []
    for field_data in fields_data:
        field = FieldService.get_field_by_id(
            db=db,
            field_id=field_data['id'],
            user_id=current_user.id
        )
        if field:
            fields.append(field)
    
    return fields
