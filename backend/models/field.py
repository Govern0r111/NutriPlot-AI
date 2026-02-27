"""
Field Model
Agricultural field with geospatial boundary information
"""
from sqlalchemy import Column, String, Float, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from geoalchemy2.shape import to_shape
from shapely.geometry import shape, mapping
from utils.database import Base
from models.base import generate_uuid, TimestampMixin, SoftDeleteMixin
import json


class Field(Base, TimestampMixin, SoftDeleteMixin):
    """
    Field model - represents an agricultural field with geospatial data
    
    Uses PostGIS GEOMETRY type for storing field boundaries as polygons
    Automatically calculates area in both acres and hectares
    """
    __tablename__ = "fields"
    
    # Primary key
    id = Column(
        UUID(as_uuid=False),
        primary_key=True,
        default=generate_uuid,
        nullable=False
    )
    
    # Foreign key to user
    user_id = Column(
        UUID(as_uuid=False),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Field information
    name = Column(
        String(255),
        nullable=False
    )
    
    crop_type = Column(
        String(100),
        nullable=True,
        index=True
    )
    
    soil_type = Column(
        String(100),
        nullable=True
    )
    
    description = Column(
        Text,
        nullable=True
    )
    
    field_image_url = Column(
        Text,
        nullable=True
    )
    
    # Geospatial data - Field boundary as polygon
    # SRID 4326 = WGS84 (standard lat/lng coordinates)
    boundary = Column(
        Geometry(
            geometry_type='POLYGON',
            srid=4326,
            spatial_index=True
        ),
        nullable=True
    )
    
    # Calculated area fields
    area_acres = Column(
        Float,
        nullable=True
    )
    
    area_hectares = Column(
        Float,
        nullable=True
    )
    
    # Additional metadata
    notes = Column(
        Text,
        nullable=True
    )
    
    # Relationships
    user = relationship(
        "User",
        back_populates="fields"
    )
    
    scans = relationship(
        "Scan",
        back_populates="field",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_fields_user_id', 'user_id'),
        Index('idx_fields_boundary', 'boundary', postgresql_using='gist'),
        Index('idx_fields_deleted_at', 'deleted_at'),
        Index('idx_fields_crop_type', 'crop_type'),
        Index('idx_fields_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Field(id={self.id}, name={self.name}, crop_type={self.crop_type})>"
    
    def to_dict(self, include_boundary=True):
        """
        Convert field to dictionary
        
        Args:
            include_boundary: Whether to include GeoJSON boundary (can be large)
        
        Returns:
            Dictionary representation of the field
        """
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'crop_type': self.crop_type,
            'soil_type': self.soil_type,
            'description': self.description,
            'area_acres': round(self.area_acres, 2) if self.area_acres else None,
            'area_hectares': round(self.area_hectares, 2) if self.area_hectares else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'deleted_at': self.deleted_at.isoformat() if self.deleted_at else None,
        }
        
        if include_boundary and self.boundary:
            data['boundary'] = self.get_boundary_geojson()
        
        return data
    
    def get_boundary_geojson(self):
        """
        Get field boundary as GeoJSON
        
        Returns:
            GeoJSON representation of the boundary polygon
        """
        if not self.boundary:
            return None
        
        try:
            # Convert PostGIS geometry to Shapely shape
            shapely_geom = to_shape(self.boundary)
            # Convert to GeoJSON
            return mapping(shapely_geom)
        except Exception as e:
            print(f"Error converting boundary to GeoJSON: {e}")
            return None
    
    def get_boundary_coordinates(self):
        """
        Get boundary coordinates as list of [lng, lat] pairs
        
        Returns:
            List of coordinate pairs [[lng, lat], [lng, lat], ...]
        """
        geojson = self.get_boundary_geojson()
        if geojson and 'coordinates' in geojson:
            # GeoJSON polygon has coordinates as [[[lng, lat], ...]]
            return geojson['coordinates'][0]
        return []
    
    def get_center_point(self):
        """
        Calculate the centroid of the field
        
        Returns:
            Dictionary with 'lat' and 'lng' of center point
        """
        if not self.boundary:
            return None
        
        try:
            shapely_geom = to_shape(self.boundary)
            centroid = shapely_geom.centroid
            return {
                'lat': centroid.y,
                'lng': centroid.x
            }
        except Exception as e:
            print(f"Error calculating centroid: {e}")
            return None
    
    @property
    def scan_count(self):
        """Get total number of scans for this field"""
        return self.scans.count()
    
    @property
    def active_scan_count(self):
        """Get number of non-deleted scans"""
        return self.scans.filter_by(deleted_at=None).count()
