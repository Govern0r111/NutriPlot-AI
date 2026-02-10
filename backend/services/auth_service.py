"""
Authentication Service
Handles all authentication operations with Supabase
"""
from utils.supabase_client import get_supabase, get_supabase_admin
from schemas.auth import UserCreate, UserLogin, GoogleAuthRequest, UserResponse
from fastapi import HTTPException, status
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Authentication service with Supabase"""
    
    @staticmethod
    async def register_user(user_data: UserCreate) -> Dict[str, Any]:
        """
        Register a new user with email/password
        
        Args:
            user_data: User registration data
            
        Returns:
            Authentication response with user and session
        """
        try:
            supabase = get_supabase()
            
            # Sign up user with Supabase
            response = supabase.auth.sign_up({
                "email": user_data.email,
                "password": user_data.password,
                "options": {
                    "data": {
                        "full_name": user_data.full_name
                    }
                }
            })
            
            if not response.user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to create user"
                )
            
            logger.info(f"User registered successfully: {user_data.email}")
            
            return {
                "user": response.user,
                "session": response.session
            }
            
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            if "already registered" in str(e).lower():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Registration failed: {str(e)}"
            )
    
    @staticmethod
    async def login_user(credentials: UserLogin) -> Dict[str, Any]:
        """
        Login user with email/password
        
        Args:
            credentials: User login credentials
            
        Returns:
            Authentication response with user and session
        """
        try:
            supabase = get_supabase()
            
            # Sign in with email and password
            response = supabase.auth.sign_in_with_password({
                "email": credentials.email,
                "password": credentials.password
            })
            
            if not response.user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            logger.info(f"User logged in successfully: {credentials.email}")
            
            return {
                "user": response.user,
                "session": response.session
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
    
    @staticmethod
    async def verify_google_token(google_data: GoogleAuthRequest) -> Dict[str, Any]:
        """
        Verify Google OAuth token and authenticate user
        
        Args:
            google_data: Google OAuth token data
            
        Returns:
            Authentication response with user and session
        """
        try:
            supabase = get_supabase()
            
            # Exchange Google token for Supabase session
            response = supabase.auth.sign_in_with_id_token({
                "provider": "google",
                "token": google_data.id_token
            })
            
            if not response.user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid Google token"
                )
            
            logger.info(f"Google sign-in successful: {response.user.email}")
            
            return {
                "user": response.user,
                "session": response.session
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Google auth error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Google authentication failed: {str(e)}"
            )
    
    @staticmethod
    async def refresh_session(refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token
        
        Args:
            refresh_token: Refresh token
            
        Returns:
            New authentication response
        """
        try:
            supabase = get_supabase()
            
            response = supabase.auth.refresh_session(refresh_token)
            
            if not response.session:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            return {
                "user": response.user,
                "session": response.session
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to refresh token"
            )
    
    @staticmethod
    async def logout_user(access_token: str) -> None:
        """
        Logout user and invalidate session
        
        Args:
            access_token: User's access token
        """
        try:
            supabase = get_supabase()
            supabase.auth.sign_out(access_token)
            logger.info("User logged out successfully")
            
        except Exception as e:
            logger.error(f"Logout error: {str(e)}")
            # Don't raise exception on logout failure
    
    @staticmethod
    async def get_user_by_token(access_token: str) -> Any:
        """
        Get user details from access token
        
        Args:
            access_token: User's access token
            
        Returns:
            User object
        """
        try:
            supabase = get_supabase()
            
            # Get user from token
            response = supabase.auth.get_user(access_token)
            
            if not response.user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired token"
                )
            
            return response.user
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Get user error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )
    
    @staticmethod
    async def request_password_reset(email: str) -> None:
        """
        Send password reset email
        
        Args:
            email: User's email address
        """
        try:
            supabase = get_supabase()
            
            supabase.auth.reset_password_for_email(email, {
                "redirect_to": "http://localhost:5173/reset-password"
            })
            
            logger.info(f"Password reset email sent to: {email}")
            
        except Exception as e:
            logger.error(f"Password reset error: {str(e)}")
            # Don't reveal if email exists or not
            pass


# Singleton instance
auth_service = AuthService()
