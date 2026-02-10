"""
Authentication Middleware
Dependencies for protecting routes with authentication
"""
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.auth_service import auth_service
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme
security = HTTPBearer()


async def get_current_user(
    authorization: Optional[str] = Header(None)
):
    """
    Dependency to get current authenticated user
    
    Usage:
        @router.get("/protected")
        async def protected_route(user = Depends(get_current_user)):
            return {"user_id": user.id}
    
    Args:
        authorization: Authorization header with Bearer token
        
    Returns:
        User object from Supabase
        
    Raises:
        HTTPException: If token is missing or invalid
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected: Bearer <token>",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Extract token
        access_token = authorization.replace("Bearer ", "")
        
        # Verify token and get user
        user = await auth_service.get_user_by_token(access_token)
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user_optional(
    authorization: Optional[str] = Header(None)
):
    """
    Dependency to get current user (optional)
    Returns None if not authenticated
    
    Usage:
        @router.get("/public-or-private")
        async def route(user = Depends(get_current_user_optional)):
            if user:
                return {"message": f"Hello {user.email}"}
            return {"message": "Hello guest"}
    
    Args:
        authorization: Authorization header with Bearer token
        
    Returns:
        User object or None
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    try:
        access_token = authorization.replace("Bearer ", "")
        user = await auth_service.get_user_by_token(access_token)
        return user
    except Exception:
        return None


def require_roles(*roles: str):
    """
    Dependency factory to require specific user roles
    
    Usage:
        @router.delete("/admin/users/{user_id}")
        async def delete_user(
            user_id: str,
            user = Depends(require_roles("admin", "moderator"))
        ):
            # Only admins and moderators can access
            pass
    
    Args:
        *roles: Required role names
        
    Returns:
        Dependency function
    """
    async def check_roles(user = Depends(get_current_user)):
        user_role = user.user_metadata.get("role", "user")
        
        if user_role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {', '.join(roles)}"
            )
        
        return user
    
    return check_roles


async def get_token_from_header(
    authorization: Optional[str] = Header(None)
) -> str:
    """
    Extract and return access token from Authorization header
    
    Args:
        authorization: Authorization header
        
    Returns:
        Access token string
        
    Raises:
        HTTPException: If token is missing or invalid format
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return authorization.replace("Bearer ", "")
