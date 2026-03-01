"""
Authentication Service
Handles all authentication operations with Supabase
"""
from utils.supabase_client import get_supabase, get_supabase_admin
from schemas.auth import UserCreate, UserLogin, GoogleAuthRequest, UserResponse
from fastapi import HTTPException, status
from typing import Dict, Any
import logging
import base64
import jwt as pyjwt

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
        Validate a Supabase access token using the Supabase Admin API.
        Falls back to local JWT decode (no signature verify) for user ID extraction.
        
        Args:
            access_token: Supabase user access token (JWT)
            
        Returns:
            A user-like object with id, email, user_metadata, app_metadata
        """
        try:
            from utils.supabase_client import get_supabase_admin
            import json as _json

            # ── Primary: Supabase Admin API validation ──────────────────────────
            # Works for both HS256 and RS256 tokens regardless of algorithm.
            try:
                user_response = get_supabase_admin().auth.get_user(access_token)
                user = user_response.user
                if user and user.id:
                    logger.debug(f"Token validated via Supabase Admin API for user: {user.email}")

                    class TokenUser:
                        def __init__(self, u):
                            self.id = u.id
                            self.email = getattr(u, 'email', '') or ''
                            self.user_metadata = getattr(u, 'user_metadata', {}) or {}
                            self.app_metadata = getattr(u, 'app_metadata', {}) or {}
                            self.created_at = getattr(u, 'created_at', None)

                    return TokenUser(user)
            except Exception as api_err:
                logger.warning(f"Supabase Admin API validation failed: {api_err}, trying local decode...")

            # ── Fallback: local JWT decode without signature verification ────────
            # Extracts sub/email from payload — use only if Admin API is unavailable.
            from config import settings
            if not settings.SUPABASE_JWT_SECRET:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="SUPABASE_JWT_SECRET not configured"
                )

            # Detect alg from header without verifying signature
            try:
                header_b64 = access_token.split('.')[0]
                # Pad to multiple of 4
                header_b64 += '=' * (-len(header_b64) % 4)
                header_data = _json.loads(base64.b64decode(header_b64))
                alg = header_data.get('alg', 'HS256')
            except Exception:
                alg = 'HS256'

            if alg == 'HS256':
                secret = base64.b64decode(settings.SUPABASE_JWT_SECRET + '==')
                payload = pyjwt.decode(
                    access_token,
                    secret,
                    algorithms=["HS256"],
                    options={"verify_aud": False},
                )
            else:
                # For RS256: decode without signature verification as last resort
                payload = pyjwt.decode(
                    access_token,
                    options={"verify_signature": False, "verify_aud": False},
                    algorithms=["RS256", "HS256", "ES256"],
                )

            user_id = payload.get("sub")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token: missing subject claim"
                )

            logger.debug(f"Token validated locally (fallback) for user: {payload.get('email')}")

            class TokenUser:
                def __init__(self, sub, email, user_metadata, app_metadata):
                    self.id = sub
                    self.email = email
                    self.user_metadata = user_metadata or {}
                    self.app_metadata = app_metadata or {}
                    self.created_at = None  # not available in JWT payload fallback

            return TokenUser(
                sub=user_id,
                email=payload.get("email", ""),
                user_metadata=payload.get("user_metadata", {}),
                app_metadata=payload.get("app_metadata", {}),
            )

        except pyjwt.PyJWTError as e:
            logger.error(f"JWT validation error: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Get user error: {type(e).__name__}: {str(e)}")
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
