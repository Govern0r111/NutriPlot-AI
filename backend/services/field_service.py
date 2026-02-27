"""
Field Service - Business Logic for Field Management

This module handles all field-related business logic including:
- Creating fields with geospatial validation
- Retrieving fields with GeoJSON formatting
- Updating field information and boundaries
- Soft deleting fields
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, and_
from geoalchemy2 import Geography
from shapely.geometry import Polygon, mapping
from shapely import wkt

from models import Field, User
from schemas.field import (
    FieldCreate, 
    FieldUpdate, 
    FieldResponse,
    FieldListItem,
    FieldStatistics
)
from schemas.common import PaginationParams
from utils.geospatial import (
    coordinates_to_geometry,
    validate_polygon,
    calculate_area_postgis
)


class FieldService:
    """Service class for field management operations"""
    
    @staticmethod
    def create_field(
        db: Session,
        field_data: FieldCreate,
        user_id: str
    ) -> Field:
        """
        Create a new field with geospatial boundary
        
        Args:
            db: Database session
            field_data: Field creation data with coordinates
            user_id: User ID from JWT token
            
        Returns:
            Created Field model instance
            
        Raises:
            ValueError: If polygon validation fails
        """
        # Coordinates are already validated by FieldCreate schema
        # The schema handles:
        # - Min 3 points
        # - Auto-close polygon
        # - Coordinate ranges
        # - Shapely validation (self-intersection, valid geometry)
        
        # Convert coordinates to PostGIS geometry (if provided)
        if field_data.coordinates:
            geometry = coordinates_to_geometry(field_data.coordinates)
            area_sqm = calculate_area_postgis(db, geometry)
            area_acres = round(area_sqm / 4046.86, 2)
            area_hectares = round(area_sqm / 10000, 2)
        else:
            geometry = None
            area_acres = None
            area_hectares = None
        
        # Create field instance
        field = Field(
            user_id=user_id,
            name=field_data.name,
            crop_type=field_data.crop_type,
            soil_type=field_data.soil_type,
            description=field_data.description,
            notes=field_data.notes,
            boundary=geometry,
            area_acres=area_acres,
            area_hectares=area_hectares
        )
        
        db.add(field)
        db.commit()
        db.refresh(field)
        
        return field
    
    @staticmethod
    def get_field_by_id(
        db: Session,
        field_id: str,
        user_id: str
    ) -> Optional[Field]:
        """
        Get a single field by ID
        
        Args:
            db: Database session
            field_id: Field UUID
            user_id: User ID for authorization check
            
        Returns:
            Field instance or None if not found/unauthorized
        """
        field = db.query(Field).filter(
            and_(
                Field.id == field_id,
                Field.user_id == user_id,
                Field.deleted_at.is_(None)  # Exclude soft-deleted
            )
        ).first()
        
        return field
    
    @staticmethod
    def get_fields(
        db: Session,
        user_id: str,
        pagination: PaginationParams,
        crop_type: Optional[str] = None
    ) -> tuple[List[Field], int]:
        """
        Get paginated list of user's fields
        
        Args:
            db: Database session
            user_id: User ID from JWT
            pagination: Pagination parameters
            crop_type: Optional filter by crop type
            
        Returns:
            Tuple of (fields list, total count)
        """
        # Base query - only non-deleted fields for this user
        query = db.query(Field).filter(
            and_(
                Field.user_id == user_id,
                Field.deleted_at.is_(None)
            )
        )
        
        # Apply crop type filter if provided
        if crop_type:
            query = query.filter(Field.crop_type == crop_type)
        
        # Get total count before pagination
        total = query.count()
        
        # Apply pagination
        fields = query\
            .order_by(Field.created_at.desc())\
            .offset(pagination.offset)\
            .limit(pagination.page_size)\
            .all()
        
        return fields, total
    
    @staticmethod
    def update_field(
        db: Session,
        field_id: str,
        user_id: str,
        field_update: FieldUpdate
    ) -> Optional[Field]:
        """
        Update field information
        
        Args:
            db: Database session
            field_id: Field UUID
            user_id: User ID for authorization
            field_update: Update data (partial)
            
        Returns:
            Updated Field or None if not found/unauthorized
        """
        # Get field with ownership check
        field = FieldService.get_field_by_id(db, field_id, user_id)
        
        if not field:
            return None
        
        # Get update data (only provided fields)
        update_data = field_update.model_dump(exclude_unset=True)
        
        # Handle boundary update separately
        if 'coordinates' in update_data:
            coordinates = update_data.pop('coordinates')
            
            # Convert to geometry
            geometry = coordinates_to_geometry(coordinates)
            
            # Recalculate area
            area_sqm = calculate_area_postgis(db, geometry)
            
            # Update geometry and areas
            field.boundary = geometry
            field.area_acres = round(area_sqm / 4046.86, 2)
            field.area_hectares = round(area_sqm / 10000, 2)
        
        # Update other fields
        for key, value in update_data.items():
            setattr(field, key, value)
        
        db.commit()
        db.refresh(field)
        
        return field
    
    @staticmethod
    def delete_field(
        db: Session,
        field_id: str,
        user_id: str
    ) -> bool:
        """
        Soft delete a field
        
        Args:
            db: Database session
            field_id: Field UUID
            user_id: User ID for authorization
            
        Returns:
            True if deleted, False if not found/unauthorized
        """
        # Get field with ownership check
        field = FieldService.get_field_by_id(db, field_id, user_id)
        
        if not field:
            return False
        
        # Soft delete (sets deleted_at timestamp)
        field.soft_delete()
        
        db.commit()
        
        return True
    
    @staticmethod
    def field_to_response(field: Field) -> Dict[str, Any]:
        """
        Convert Field model to response dictionary with GeoJSON
        
        Args:
            field: Field model instance
            
        Returns:
            Dictionary with field data and GeoJSON boundary
        """
        return {
            "id": str(field.id),
            "user_id": field.user_id,
            "name": field.name,
            "crop_type": field.crop_type,
            "soil_type": field.soil_type,
            "description": field.description,
            "notes": field.notes,
            "area_acres": field.area_acres,
            "area_hectares": field.area_hectares,
            "boundary": field.get_boundary_geojson(),  # GeoJSON format
            "center": field.get_center_point(),  # [lng, lat]
            "scan_count": field.scan_count,
            "field_image_url": getattr(field, 'field_image_url', None),
            "created_at": field.created_at.isoformat() if field.created_at else None,
            "updated_at": field.updated_at.isoformat() if field.updated_at else None
        }
    
    @staticmethod
    def get_field_statistics(
        db: Session,
        user_id: str
    ) -> FieldStatistics:
        """
        Get statistics about user's fields
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            FieldStatistics schema
        """
        # Query field statistics
        stats = db.query(
            func.count(Field.id).label('total_fields'),
            func.sum(Field.area_acres).label('total_acres'),
            func.avg(Field.area_acres).label('avg_acres')
        ).filter(
            and_(
                Field.user_id == user_id,
                Field.deleted_at.is_(None)
            )
        ).first()
        
        # Get crop type breakdown
        crop_counts = db.query(
            Field.crop_type,
            func.count(Field.id).label('count')
        ).filter(
            and_(
                Field.user_id == user_id,
                Field.deleted_at.is_(None),
                Field.crop_type.isnot(None)
            )
        ).group_by(Field.crop_type).all()
        
        return FieldStatistics(
            total_fields=stats.total_fields or 0,
            total_area_acres=round(stats.total_acres or 0, 2),
            total_area_hectares=round((stats.total_acres or 0) * 0.404686, 2),
            average_field_size_acres=round(stats.avg_acres or 0, 2),
            crops={crop: count for crop, count in crop_counts}
        )
