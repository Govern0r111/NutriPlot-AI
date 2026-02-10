"""
User Model
Stores user information (synced with Supabase Auth)
"""
from sqlalchemy import Column, String, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from utils.database import Base
from models.base import generate_uuid, TimestampMixin


class User(Base, TimestampMixin):
    """
    User model - synced with Supabase Auth
    
    This model stores additional user data beyond authentication.
    The id should match the Supabase auth.users.id
    """
    __tablename__ = "users"
    
    # Primary key (matches Supabase auth user ID)
    id = Column(
        UUID(as_uuid=False),
        primary_key=True,
        default=generate_uuid,
        nullable=False
    )
    
    # User details
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )
    
    full_name = Column(
        String(255),
        nullable=True
    )
    
    avatar_url = Column(
        String(512),
        nullable=True
    )
    
    # User role (default: 'user', can be 'admin', 'moderator', etc.)
    role = Column(
        String(50),
        default='user',
        nullable=False
    )
    
    # User preferences (can store JSON)
    phone = Column(
        String(20),
        nullable=True
    )
    
    location = Column(
        String(255),
        nullable=True
    )
    
    # Relationships
    fields = relationship(
        "Field",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    scans = relationship(
        "Scan",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_users_email', 'email'),
        Index('idx_users_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'avatar_url': self.avatar_url,
            'role': self.role,
            'phone': self.phone,
            'location': self.location,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
