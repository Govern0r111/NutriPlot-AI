"""
Scan Routes - API Endpoints for Scan Management

This module provides REST API endpoints for:
- Creating scans with image upload and ML prediction
- Retrieving scan lists with pagination and filtering
- Getting individual scan details
- Deleting scans
- Scan statistics
"""

from typing import Optional
import math
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query, Request
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from schemas.scan import (
    ScanCreate,
    ScanResponse,
    ScanListItem,
    ScanListResponse,
    ScanFilterParams,
    ScanStatistics,
    LocationPoint
)
from schemas.common import (
    PaginationParams,
    DeleteResponse
)
from services.scan_service import ScanService
from utils.database import get_db
from utils.auth_middleware import get_current_user
from utils.validators import (
    validate_coordinates,
    validate_image_file,
    sanitize_string
)
from utils.exceptions import ValidationError
from models import User
from config import settings
import logging

logger = logging.getLogger(__name__)

# Initialize rate limiter for scan endpoints
limiter = Limiter(key_func=get_remote_address)

# Create router
router = APIRouter(
    prefix="/api/v1/scans",
    tags=["scans"]
)


@router.post(
    "",
    response_model=ScanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new scan",
    description="Upload leaf image, run ML prediction, and create scan record. "
                "This is the complete diagnostic workflow. "
                "Rate limit: 10 requests per minute per IP."
)
@limiter.limit("10/minute")  # Phase 13.2: Stricter limit for resource-intensive scan creation
async def create_scan(
    request: Request,
    field_id: Optional[str] = Form(None, description="Field UUID (optional)"),
    image: Optional[UploadFile] = File(None, description="Leaf image for ML analysis (JPEG/PNG)"),
    field_image: Optional[UploadFile] = File(None, description="Field overview image (optional)"),
    latitude: Optional[float] = Form(None, description="GPS latitude"),
    longitude: Optional[float] = Form(None, description="GPS longitude"),
    notes: Optional[str] = Form(None, description="Optional notes"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new scan with complete diagnostic workflow:
    
    **Required**:
    - **field_id**: UUID of the field being scanned
    - **image**: Leaf image file (JPEG, PNG, max 10MB)
    
    **Optional**:
    - **latitude**: GPS latitude (-90 to 90)
    - **longitude**: GPS longitude (-180 to 180)
    - **notes**: Additional notes or observations
    
    **Process**:
    1. Verify field exists and belongs to user
    2. Upload image to Supabase Storage
    3. Generate 300x300 thumbnail
    4. Run ML inference for deficiency detection
    5. Save scan with results to database
    6. Return complete scan details
    
    **Returns**:
    - Scan details with ML prediction
    - Image and thumbnail URLs
    - Confidence score and severity
    - Processing time
    
    **Errors**:
    - 400: Invalid image format or field not found
    - 413: Image too large (> 10MB)
    - 500: Upload or prediction failure
    """
    # At least a leaf image is required for ML analysis
    if not image or not image.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A leaf image is required for scan analysis"
        )

    # Upload field overview image if provided (updates field record)
    if field_image and field_image.filename and field_id:
        from services.storage_service import StorageService
        try:
            fi_data = await field_image.read()
            _, fi_url = await StorageService.upload_image(
                file_data=fi_data,
                filename=field_image.filename,
                user_id=current_user.id,
                bucket_name=settings.STORAGE_BUCKET_FIELDS
            )
            # Update field record with the image URL
            from models import Field
            from sqlalchemy import and_
            target_field = db.query(Field).filter(
                and_(Field.id == field_id, Field.user_id == current_user.id)
            ).first()
            if target_field:
                target_field.field_image_url = fi_url
                db.commit()
        except Exception as fe:
            logger.warning(f"Field image upload during scan creation failed: {str(fe)}")

    # Read image data
    image_data = await image.read()
    
    # Validate image file (Phase 12.2 - Input Validation)
    validate_image_file(
        file_data=image_data,
        filename=image.filename,
        max_size_mb=settings.MAX_UPLOAD_SIZE // (1024 * 1024)
    )
    
    # Validate and sanitize notes
    if notes:
        notes = sanitize_string(notes, max_length=500)
    
    # Create location if coordinates provided
    location = None
    if latitude is not None and longitude is not None:
        # Validate coordinates (Phase 12.2 - Coordinate Validation)
        validate_coordinates(latitude, longitude)
        location = LocationPoint(lat=latitude, lng=longitude)
    
    try:
        # Create scan data object
        scan_data = ScanCreate(
            field_id=field_id,
            location=location,
            notes=notes
        )
        
        # Create scan using service
        scan = await ScanService.create_scan(
            db=db,
            scan_data=scan_data,
            image_data=image_data,
            image_filename=image.filename,
            user_id=current_user.id
        )
        
        # Convert to response
        response_data = ScanService.scan_to_response(scan, include_field=True)
        
        return ScanResponse(**response_data)
        
    except ValueError as e:
        # Field not found or validation error
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"❌ Scan creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create scan: {str(e)}"
        )


@router.get(
    "",
    response_model=ScanListResponse,
    summary="List user's scans",
    description="Get paginated list of scans with optional filtering by "
                "field, deficiency type, severity, and date range."
)
async def list_scans(
    pagination: PaginationParams = Depends(),
    field_id: Optional[str] = Query(None, description="Filter by field UUID"),
    deficiency: Optional[str] = Query(None, description="Filter by deficiency type"),
    severity: Optional[str] = Query(None, description="Filter by severity (Mild/Moderate/Severe)"),
    min_confidence: Optional[float] = Query(None, ge=0, le=1, description="Minimum confidence score"),
    start_date: Optional[str] = Query(None, description="Start date (ISO 8601)"),
    end_date: Optional[str] = Query(None, description="End date (ISO 8601)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a paginated list of scans with optional filtering:
    
    **Pagination**:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 10, max: 100)
    
    **Filters**:
    - **field_id**: Only scans for specific field
    - **deficiency**: Filter by deficiency type
    - **severity**: Filter by severity level
    - **min_confidence**: Only scans with confidence >= this value
    - **start_date**: Scans created after this date
    - **end_date**: Scans created before this date
    
    **Returns**:
    - Total count of matching scans
    - Pagination info
    - List of scans with details
    
    **Sorting**: Results sorted by created_at (newest first)
    """
    try:
        # Parse dates if provided
        from datetime import datetime
        parsed_start = datetime.fromisoformat(start_date.replace('Z', '+00:00')) if start_date else None
        parsed_end = datetime.fromisoformat(end_date.replace('Z', '+00:00')) if end_date else None
        
        # Create filters object
        filters = ScanFilterParams(
            field_id=field_id,
            deficiency=deficiency,
            severity=severity,
            min_confidence=min_confidence,
            start_date=parsed_start,
            end_date=parsed_end
        ) if any([field_id, deficiency, severity, min_confidence, start_date, end_date]) else None
        
        # Get scans from service
        scans, total = ScanService.get_scans(
            db=db,
            user_id=current_user.id,
            pagination=pagination,
            filters=filters
        )
        
        # Convert to list items
        scan_items = [
            ScanListItem(**ScanService.scan_to_response(scan, include_field=True))
            for scan in scans
        ]
        
        return ScanListResponse(
            total=total,
            page=pagination.page,
            per_page=pagination.page_size,
            pages=math.ceil(total / pagination.page_size) if pagination.page_size else 0,
            scans=scan_items
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to retrieve scans: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve scans: {str(e)}"
        )


@router.get(
    "/{scan_id}",
    response_model=ScanResponse,
    summary="Get scan by ID",
    description="Retrieve detailed information about a specific scan."
)
async def get_scan(
    scan_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed information about a specific scan:
    
    - **scan_id**: UUID of the scan
    
    Returns complete scan data including:
    - Image and thumbnail URLs
    - GPS location
    - ML prediction results
    - Confidence score
    - Severity level
    - Processing time
    - Field details
    - Timestamps
    
    Returns 404 if scan not found or doesn't belong to user.
    """
    # Get scan with ownership check
    scan = ScanService.get_scan_by_id(
        db=db,
        scan_id=scan_id,
        user_id=current_user.id
    )
    
    if not scan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan with ID {scan_id} not found"
        )
    
    # Convert to response
    response_data = ScanService.scan_to_response(scan, include_field=True)
    return ScanResponse(**response_data)


@router.delete(
    "/{scan_id}",
    response_model=DeleteResponse,
    summary="Delete scan",
    description="Soft delete a scan. Optionally delete images from storage."
)
async def delete_scan(
    scan_id: str,
    delete_images: bool = Query(False, description="Also delete images from storage"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Soft delete a scan:
    
    - **scan_id**: UUID of the scan to delete
    - **delete_images**: If true, also delete images from storage
    
    This operation:
    - Sets deleted_at timestamp (soft delete)
    - Scan no longer appears in listings
    - Optionally removes images from Supabase Storage
    - Can be restored by clearing deleted_at
    
    Returns 404 if scan not found or doesn't belong to user.
    """
    # Delete scan using service
    success = ScanService.delete_scan(
        db=db,
        scan_id=scan_id,
        user_id=current_user.id,
        delete_images=delete_images
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan with ID {scan_id} not found"
        )
    
    return DeleteResponse(
        message="Scan deleted successfully",
        deleted_id=scan_id
    )


@router.get(
    "/statistics/summary",
    response_model=ScanStatistics,
    summary="Get scan statistics",
    description="Get statistical summary of user's scans including "
                "deficiency breakdown, severity distribution, and average confidence."
)
async def get_scan_statistics(
    field_id: Optional[str] = Query(None, description="Filter by field ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get statistical summary of scans:
    
    **Optional**:
    - **field_id**: Get statistics for specific field only
    
    Returns:
    - **total_scans**: Total number of scans
    - **deficiencies**: Dictionary of deficiency types and counts
    - **severities**: Dictionary of severity levels and counts
    - **average_confidence**: Average confidence score across all scans
    
    Useful for dashboard displays and field health analytics.
    """
    stats = ScanService.get_scan_statistics(
        db=db,
        user_id=current_user.id,
        field_id=field_id
    )
    
    return stats


# ============================================================================
# PHASE 11: GEOSPATIAL QUERY ENDPOINT - NEARBY SCANS
# ============================================================================

@router.get(
    "/nearby",
    response_model=ScanListResponse,
    summary="Find scans near location",
    description="Find all scans within specified radius of GPS coordinates."
)
async def get_nearby_scans(
    lat: float = Query(..., description="Center latitude", ge=-90, le=90),
    lng: float = Query(..., description="Center longitude", ge=-180, le=180),
    radius_meters: float = Query(1000, description="Search radius in meters", gt=0, le=50000),
    field_id: Optional[str] = Query(None, description="Filter by field ID"),
    deficiency: Optional[str] = Query(None, description="Filter by deficiency type"),
    severity: Optional[str] = Query(None, description="Filter by severity level"),
    limit: int = Query(20, ge=1, le=100, description="Max results to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Find scans within a radius of given GPS coordinates.
    
    **Query Parameters**:
    - **lat**: Center latitude (-90 to 90) [REQUIRED]
    - **lng**: Center longitude (-180 to 180) [REQUIRED]
    - **radius_meters**: Search radius in meters (default: 1000m, max: 50km)
    - **field_id**: Optional field ID filter
    - **deficiency**: Optional deficiency type filter
    - **severity**: Optional severity level filter
    - **limit**: Maximum results (1-100, default: 20)
    
    **Returns**:
    - List of scans ordered by distance from center point
    - Each scan includes distance_meters field
    - Filtered by user ownership
    
    **Use Cases**:
    - Find scans near a specific problem area
    - Analyze deficiency patterns in a region
    - Map disease spread or nutrient deficiency clusters
    - Field health monitoring by location
    """
    # Import geospatial utility
    from utils.geospatial import find_nearby_points
    from models.scan import Scan
    
    # Find nearby scan IDs using spatial query
    nearby_results = find_nearby_points(
        db=db,
        lat=lat,
        lng=lng,
        radius_meters=radius_meters,
        table='scans'
    )
    
    # Extract scan IDs
    nearby_scan_ids = [str(row[0]) for row in nearby_results]
    
    if not nearby_scan_ids:
        return ScanListResponse(
            scans=[],
            total=0,
            page=1,
            per_page=limit,
            pages=0
        )
    
    # Build filter for ScanService
    from models.scan import Scan
    from sqlalchemy import and_
    
    # Base query: user's scans that are nearby
    filters = [
        Scan.user_id == current_user.id,
        Scan.id.in_(nearby_scan_ids),
        Scan.deleted_at.is_(None)
    ]
    
    # Add optional filters
    if field_id:
        filters.append(Scan.field_id == field_id)
    if deficiency:
        filters.append(Scan.predicted_deficiency == deficiency)
    if severity:
        filters.append(Scan.severity == severity)
    
    # Query scans
    query = db.query(Scan).filter(and_(*filters))
    
    # Order by distance (match order from spatial query)
    scan_id_to_distance = {str(row[0]): row[1] for row in nearby_results}
    scans = query.all()
    
    # Sort by distance and limit
    scans.sort(key=lambda s: scan_id_to_distance.get(str(s.id), float('inf')))
    scans = scans[:limit]
    
    # Convert to response format
    from schemas.scan import ScanListItem
    
    scan_items = []
    for scan in scans:
        distance = scan_id_to_distance.get(str(scan.id), 0)
        
        scan_item = ScanListItem(
            id=str(scan.id),
            field_id=str(scan.field_id),
            field_name=scan.field.name if scan.field else None,
            image_url=scan.image_url,
            thumbnail_url=scan.thumbnail_url,
            predicted_deficiency=scan.predicted_deficiency,
            confidence_score=scan.confidence_score,
            severity=scan.severity,
            location=LocationPoint(
                latitude=scan.location_lat,
                longitude=scan.location_lng
            ) if scan.location_lat and scan.location_lng else None,
            notes=scan.notes,
            created_at=scan.created_at,
            distance_meters=round(distance, 2)  # Include distance
        )
        scan_items.append(scan_item)
    
    return ScanListResponse(
        scans=scan_items,
        total=len(scan_items),
        page=1,
        per_page=limit,
        pages=1
    )
