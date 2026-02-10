"""
Scan Service - Business Logic for Scan Management

This module handles all scan-related business logic including:
- Creating scans with image upload and ML prediction
- Retrieving scans with filtering and pagination
- Updating scan information
- Soft deleting scans
"""

from typing import List, Optional, Dict, Any, Tuple
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from datetime import datetime

from models import Scan, Field, User
from schemas.scan import (
    ScanCreate,
    ScanResponse,
    ScanListItem,
    ScanFilterParams,
    ScanStatistics,
    LocationPoint
)
from schemas.common import PaginationParams
from services.storage_service import StorageService
from services.ml_engine import predict_deficiency
from utils.geospatial import point_to_geometry, geometry_to_point
import logging

logger = logging.getLogger(__name__)


class ScanService:
    """Service class for scan management operations"""
    
    @staticmethod
    async def create_scan(
        db: Session,
        scan_data: ScanCreate,
        image_data: bytes,
        image_filename: str,
        user_id: str
    ) -> Scan:
        """
        Create a new scan with image upload and ML prediction
        
        This is the complete diagnostic workflow:
        1. Verify field exists and belongs to user
        2. Upload image to storage
        3. Generate thumbnail
        4. Run ML inference
        5. Create scan record with results
        6. Save GPS location if provided
        
        Args:
            db: Database session
            scan_data: Scan creation data (field_id, location)
            image_data: Image file bytes
            image_filename: Original filename
            user_id: User ID from JWT token
            
        Returns:
            Created Scan model instance
            
        Raises:
            ValueError: If field not found or doesn't belong to user
            Exception: If upload or prediction fails
        """
        # Step 1: Verify field exists and belongs to user
        field = db.query(Field).filter(
            and_(
                Field.id == scan_data.field_id,
                Field.user_id == user_id,
                Field.deleted_at.is_(None)
            )
        ).first()
        
        if not field:
            raise ValueError(
                f"Field {scan_data.field_id} not found or does not belong to user"
            )
        
        logger.info(f"📸 Creating scan for field '{field.name}' (user: {user_id})")
        
        # Step 2 & 3: Upload image and generate thumbnail
        try:
            upload_result = await StorageService.upload_scan_image(
                file_data=image_data,
                filename=image_filename,
                user_id=user_id
            )
            
            image_url = upload_result['image_url']
            thumbnail_url = upload_result['thumbnail_url']
            
        except Exception as e:
            logger.error(f"❌ Image upload failed: {str(e)}")
            raise Exception(f"Failed to upload image: {str(e)}")
        
        # Step 4: Run ML inference
        try:
            prediction = predict_deficiency(image_data)
            
            deficiency = prediction['deficiency']
            confidence = prediction['confidence']
            processing_time = prediction['processing_time_ms']
            
            # Determine severity based on confidence
            # High confidence (>90%) = Severe
            # Medium confidence (70-90%) = Moderate 
            # Low confidence (<70%) = Mild or Inconclusive
            if not prediction['is_conclusive']:
                severity = "Inconclusive"
            elif confidence >= 0.90:
                severity = "Severe"
            elif confidence >= 0.70:
                severity = "Moderate"
            else:
                severity = "Mild"
            
        except Exception as e:
            logger.error(f"❌ ML prediction failed: {str(e)}")
            raise Exception(f"Failed to run prediction: {str(e)}")
        
        # Step 5: Create GPS location geometry if provided
        location_geom = None
        if scan_data.location:
            try:
                location_geom = point_to_geometry(
                    scan_data.location.lat,
                    scan_data.location.lng
                )
            except Exception as e:
                logger.warning(f"⚠️  Failed to create location geometry: {e}")
        
        # Step 6: Create scan record
        scan = Scan(
            field_id=scan_data.field_id,
            user_id=user_id,
            image_url=image_url,
            thumbnail_url=thumbnail_url,
            location=location_geom,
            deficiency_detected=deficiency,
            confidence_score=confidence,
            severity=severity,
            processing_time_ms=processing_time,
            model_version="1.0.0",  # From settings or ML engine
            notes=scan_data.notes
        )
        
        db.add(scan)
        db.commit()
        db.refresh(scan)
        
        logger.info(
            f"✅ Scan created: {deficiency} "
            f"(confidence: {confidence:.2%}, severity: {severity})"
        )
        
        return scan
    
    @staticmethod
    def get_scan_by_id(
        db: Session,
        scan_id: str,
        user_id: str
    ) -> Optional[Scan]:
        """
        Get a single scan by ID
        
        Args:
            db: Database session
            scan_id: Scan UUID
            user_id: User ID for authorization check
            
        Returns:
            Scan instance or None if not found/unauthorized
        """
        scan = db.query(Scan).filter(
            and_(
                Scan.id == scan_id,
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None)
            )
        ).first()
        
        return scan
    
    @staticmethod
    def get_scans(
        db: Session,
        user_id: str,
        pagination: PaginationParams,
        filters: Optional[ScanFilterParams] = None
    ) -> Tuple[List[Scan], int]:
        """
        Get paginated list of user's scans with filtering
        
        Args:
            db: Database session
            user_id: User ID from JWT
            pagination: Pagination parameters
            filters: Optional scan filters
            
        Returns:
            Tuple of (scans list, total count)
        """
        # Base query - only non-deleted scans for this user
        query = db.query(Scan).filter(
            and_(
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None)
            )
        )
        
        # Apply filters if provided
        if filters:
            # Filter by field_id
            if filters.field_id:
                query = query.filter(Scan.field_id == filters.field_id)
            
            # Filter by deficiency type
            if filters.deficiency:
                query = query.filter(Scan.deficiency_detected == filters.deficiency)
            
            # Filter by severity
            if filters.severity:
                query = query.filter(Scan.severity == filters.severity)
            
            # Filter by minimum confidence
            if filters.min_confidence is not None:
                query = query.filter(Scan.confidence_score >= filters.min_confidence)
            
            # Filter by date range
            if filters.start_date:
                query = query.filter(Scan.created_at >= filters.start_date)
            if filters.end_date:
                query = query.filter(Scan.created_at <= filters.end_date)
        
        # Get total count before pagination
        total = query.count()
        
        # Apply sorting and pagination
        scans = query\
            .order_by(Scan.created_at.desc())\
            .offset(pagination.offset)\
            .limit(pagination.page_size)\
            .all()
        
        return scans, total
    
    @staticmethod
    def delete_scan(
        db: Session,
        scan_id: str,
        user_id: str,
        delete_images: bool = False
    ) -> bool:
        """
        Soft delete a scan
        
        Args:
            db: Database session
            scan_id: Scan UUID
            user_id: User ID for authorization
            delete_images: Whether to also delete images from storage
            
        Returns:
            True if deleted, False if not found/unauthorized
        """
        # Get scan with ownership check
        scan = ScanService.get_scan_by_id(db, scan_id, user_id)
        
        if not scan:
            return False
        
        # Optionally delete images from storage
        if delete_images:
            try:
                # Extract filename from URL
                # URL format: https://.../storage/v1/object/public/bucket/user_id/filename
                image_filename = scan.image_url.split('/')[-1]
                thumbnail_filename = scan.thumbnail_url.split('/')[-1]
                
                # Delete from storage (async, but we don't await)
                import asyncio
                asyncio.create_task(
                    StorageService.delete_image(image_filename, user_id)
                )
                asyncio.create_task(
                    StorageService.delete_image(
                        thumbnail_filename,
                        user_id,
                        bucket_name="leaf-thumbnails"
                    )
                )
                
                logger.info(f"🗑️  Scheduled deletion of images for scan {scan_id}")
                
            except Exception as e:
                logger.warning(f"⚠️  Failed to delete images: {e}")
                # Continue with soft delete even if image deletion fails
        
        # Soft delete
        scan.soft_delete()
        db.commit()
        
        logger.info(f"✅ Scan {scan_id} soft deleted")
        
        return True
    
    @staticmethod
    def scan_to_response(scan: Scan, include_field: bool = False) -> Dict[str, Any]:
        """
        Convert Scan model to response dictionary
        
        Args:
            scan: Scan model instance
            include_field: Whether to include field details
            
        Returns:
            Dictionary with scan data
        """
        result = {
            "id": str(scan.id),
            "field_id": str(scan.field_id),
            "user_id": scan.user_id,
            "image_url": scan.image_url,
            "thumbnail_url": scan.thumbnail_url,
            "location": scan.get_location_coordinates() if scan.location else None,
            "deficiency_detected": scan.deficiency_detected,
            "confidence_score": scan.confidence_score,
            "severity": scan.severity,
            "processing_time_ms": scan.processing_time_ms,
            "model_version": scan.model_version,
            "notes": scan.notes,
            "created_at": scan.created_at.isoformat() if scan.created_at else None
        }
        
        # Include field details if requested
        if include_field and scan.field:
            result["field"] = {
                "id": str(scan.field.id),
                "name": scan.field.name,
                "crop_type": scan.field.crop_type,
                "area_acres": scan.field.area_acres
            }
        
        return result
    
    @staticmethod
    def get_scan_statistics(
        db: Session,
        user_id: str,
        field_id: Optional[str] = None
    ) -> ScanStatistics:
        """
        Get statistics about user's scans
        
        Args:
            db: Database session
            user_id: User ID
            field_id: Optional field_id to filter statistics
            
        Returns:
            ScanStatistics schema
        """
        # Base query
        query = db.query(Scan).filter(
            and_(
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None)
            )
        )
        
        # Filter by field if provided
        if field_id:
            query = query.filter(Scan.field_id == field_id)
        
        # Get total count
        total_scans = query.count()
        
        # Get deficiency breakdown
        deficiency_counts = db.query(
            Scan.deficiency_detected,
            func.count(Scan.id).label('count')
        ).filter(
            and_(
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None),
                Scan.field_id == field_id if field_id else True
            )
        ).group_by(Scan.deficiency_detected).all()
        
        # Get severity breakdown
        severity_counts = db.query(
            Scan.severity,
            func.count(Scan.id).label('count')
        ).filter(
            and_(
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None),
                Scan.field_id == field_id if field_id else True
            )
        ).group_by(Scan.severity).all()
        
        # Calculate average confidence
        avg_confidence = db.query(
            func.avg(Scan.confidence_score)
        ).filter(
            and_(
                Scan.user_id == user_id,
                Scan.deleted_at.is_(None),
                Scan.field_id == field_id if field_id else True
            )
        ).scalar() or 0.0
        
        return ScanStatistics(
            total_scans=total_scans,
            deficiencies={def_type: count for def_type, count in deficiency_counts},
            severities={sev: count for sev, count in severity_counts},
            average_confidence=round(avg_confidence, 4)
        )
