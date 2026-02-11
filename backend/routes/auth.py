"""
Authentication Routes
API endpoints for user authentication
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from schemas.auth import (
    UserCreate, UserLogin, TokenResponse, GoogleAuthRequest,
    RefreshTokenRequest, PasswordResetRequest, MessageResponse,
    UserResponse
)
from services.auth_service import auth_service
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Initialize rate limiter for authentication endpoints
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")  # Phase 13.2: Prevent spam registration
async def register(request: Request, user_data: UserCreate):
    """
    Register a new user with email and password
    
    - **email**: Valid email address
    - **password**: Password (minimum 6 characters)
    - **full_name**: Optional full name
    """
    result = await auth_service.register_user(user_data)
    
    return TokenResponse(
        access_token=result["session"].access_token,
        refresh_token=result["session"].refresh_token,
        expires_in=result["session"].expires_in,
        user=UserResponse(
            id=result["user"].id,
            email=result["user"].email,
            full_name=result["user"].user_metadata.get("full_name"),
            avatar_url=result["user"].user_metadata.get("avatar_url"),
            created_at=result["user"].created_at
        )
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")  # Phase 13.2: Prevent brute force login attempts
async def login(request: Request, credentials: UserLogin):
    """
    Login with email and password
    
    - **email**: Registered email address
    - **password**: User password
    """
    result = await auth_service.login_user(credentials)
    
    return TokenResponse(
        access_token=result["session"].access_token,
        refresh_token=result["session"].refresh_token,
        expires_in=result["session"].expires_in,
        user=UserResponse(
            id=result["user"].id,
            email=result["user"].email,
            full_name=result["user"].user_metadata.get("full_name"),
            avatar_url=result["user"].user_metadata.get("avatar_url"),
            created_at=result["user"].created_at
        )
    )


@router.post("/google", response_model=TokenResponse)
async def google_auth(google_data: GoogleAuthRequest):
    """
    Authenticate with Google OAuth
    
    - **id_token**: Google ID token from OAuth flow
    - **access_token**: Optional Google access token
    """
    result = await auth_service.verify_google_token(google_data)
    
    return TokenResponse(
        access_token=result["session"].access_token,
        refresh_token=result["session"].refresh_token,
        expires_in=result["session"].expires_in,
        user=UserResponse(
            id=result["user"].id,
            email=result["user"].email,
            full_name=result["user"].user_metadata.get("full_name"),
            avatar_url=result["user"].user_metadata.get("avatar_url"),
            created_at=result["user"].created_at
        )
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(token_data: RefreshTokenRequest):
    """
    Refresh access token using refresh token
    
    - **refresh_token**: Valid refresh token
    """
    result = await auth_service.refresh_session(token_data.refresh_token)
    
    return TokenResponse(
        access_token=result["session"].access_token,
        refresh_token=result["session"].refresh_token,
        expires_in=result["session"].expires_in,
        user=UserResponse(
            id=result["user"].id,
            email=result["user"].email,
            full_name=result["user"].user_metadata.get("full_name"),
            avatar_url=result["user"].user_metadata.get("avatar_url"),
            created_at=result["user"].created_at
        )
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(authorization: Optional[str] = Header(None)):
    """
    Logout user and invalidate session
    
    Requires Authorization header with Bearer token
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )
    
    access_token = authorization.replace("Bearer ", "")
    await auth_service.logout_user(access_token)
    
    return MessageResponse(message="Logged out successfully")


@router.get("/me", response_model=UserResponse)
async def get_current_user(authorization: Optional[str] = Header(None)):
    """
    Get current authenticated user details
    
    Requires Authorization header with Bearer token
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )
    
    access_token = authorization.replace("Bearer ", "")
    user = await auth_service.get_user_by_token(access_token)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.user_metadata.get("full_name"),
        avatar_url=user.user_metadata.get("avatar_url"),
        created_at=user.created_at
    )


@router.post("/password-reset", response_model=MessageResponse)
async def request_password_reset(reset_data: PasswordResetRequest):
    """
    Request password reset email
    
    - **email**: Registered email address
    """
    await auth_service.request_password_reset(reset_data.email)
    
    return MessageResponse(
        message="If the email exists, a password reset link has been sent"
    )


@router.get("/health")
async def auth_health():
    """Authentication service health check"""
    return {
        "status": "healthy",
        "service": "authentication"
    }
