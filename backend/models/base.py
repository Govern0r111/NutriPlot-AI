"""
Database Models - Base Configuration
Shared imports and base classes for all models
"""
from sqlalchemy import Column, String, DateTime, Boolean, Integer, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
import uuid


def generate_uuid():
    """Generate UUID for primary keys"""
    return str(uuid.uuid4())


# Common columns mixin
class TimestampMixin:
    """Mixin for created_at and updated_at timestamps"""
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class SoftDeleteMixin:
    """Mixin for soft delete functionality"""
    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        index=True
    )
    
    @property
    def is_deleted(self):
        """Check if record is soft deleted"""
        return self.deleted_at is not None
    
    def soft_delete(self):
        """Mark record as deleted"""
        self.deleted_at = func.now()
    
    def restore(self):
        """Restore soft deleted record"""
        self.deleted_at = None
