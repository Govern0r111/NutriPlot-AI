"""
Scan Model
Plant leaf scan with ML diagnosis results
"""
from sqlalchemy import Column, String, Float, ForeignKey, Index, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping
from utils.database import Base
from models.base import generate_uuid, TimestampMixin, SoftDeleteMixin


class Scan(Base, TimestampMixin, SoftDeleteMixin):
    """
    Scan model - represents a plant leaf scan with ML analysis results
    
    Stores image URLs, GPS location, and deficiency detection results
    """
    __tablename__ = "scans"
    
    # Primary key
    id = Column(
        UUID(as_uuid=False),
        primary_key=True,
        default=generate_uuid,
        nullable=False
    )
    
    # Foreign keys
    field_id = Column(
        UUID(as_uuid=False),
        ForeignKey('fields.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    user_id = Column(
        UUID(as_uuid=False),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Image storage
    image_url = Column(
        String(512),
        nullable=False
    )
    
    thumbnail_url = Column(
        String(512),
        nullable=True
    )
    
    # GPS location of scan (POINT geometry)
    location = Column(
        Geometry(
            geometry_type='POINT',
            srid=4326,
            spatial_index=True
        ),
        nullable=True
    )
    
    # ML Model results
    deficiency_detected = Column(
        String(100),
        nullable=True,
        index=True
    )
    
    confidence_score = Column(
        Float,
        nullable=True
    )
    
    severity = Column(
        String(50),
        nullable=True  # 'mild', 'moderate', 'severe'
    )
    
    model_version = Column(
        String(50),
        nullable=True
    )
    
    # Processing metadata
    processing_time_ms = Column(
        Integer,
        nullable=True
    )
    
    # Relationships
    field = relationship(
        "Field",
        back_populates="scans"
    )
    
    user = relationship(
        "User",
        back_populates="scans"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_scans_field_id', 'field_id'),
        Index('idx_scans_user_id', 'user_id'),
        Index('idx_scans_location', 'location', postgresql_using='gist'),
        Index('idx_scans_created_at', 'created_at'),
        Index('idx_scans_deficiency', 'deficiency_detected'),
        Index('idx_scans_deleted_at', 'deleted_at'),
    )
    
    def __repr__(self):
        return f"<Scan(id={self.id}, deficiency={self.deficiency_detected}, confidence={self.confidence_score})>"
    
    def to_dict(self, include_relations=False):
        """Convert scan to dictionary"""
        data = {
            'id': self.id,
            'field_id': self.field_id,
            'user_id': self.user_id,
            'image_url': self.image_url,
            'thumbnail_url': self.thumbnail_url,
            'deficiency_detected': self.deficiency_detected,
            'confidence_score': round(self.confidence_score, 4) if self.confidence_score else None,
            'severity': self.severity,
            'model_version': self.model_version,
            'processing_time_ms': self.processing_time_ms,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if self.location:
            data['location'] = self.get_location_coordinates()
        
        if include_relations:
            if self.field:
                data['field_name'] = self.field.name
                data['crop_type'] = self.field.crop_type
        
        return data
    
    def get_location_coordinates(self):
        """Get GPS coordinates as dictionary"""
        if not self.location:
            return None
        
        try:
            shapely_point = to_shape(self.location)
            return {
                'lat': shapely_point.y,
                'lng': shapely_point.x
            }
        except Exception as e:
            print(f"Error converting location: {e}")
            return None
