"""
Authentication Schemas
Pydantic models for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema"""

    email: EmailStr


class UserCreate(UserBase):
    """User registration schema"""

    password: str = Field(
        ..., min_length=6, description="Password must be at least 6 characters"
    )
    full_name: Optional[str] = None


class UserLogin(UserBase):
    """User login schema"""

    password: str


class UserResponse(UserBase):
    """User response schema"""

    id: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Authentication token response"""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None
    user: UserResponse


class GoogleAuthRequest(BaseModel):
    """Google OAuth token schema"""

    id_token: str
    access_token: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""

    refresh_token: str


class PasswordResetRequest(BaseModel):
    """Password reset request schema"""

    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation schema"""

    token: str
    new_password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    """User profile update schema"""

    full_name: Optional[str] = None
    avatar_url: Optional[str] = None


class MessageResponse(BaseModel):
    """Generic message response"""

    message: str
    detail: Optional[str] = None
