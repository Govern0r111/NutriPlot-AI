"""
Development mode authentication bypass
WARNING: Only use in development when Supabase is unavailable
"""
from fastapi import Header, HTTPException
from typing import Optional
import uuid

# Development mode - set to True to bypass Supabase auth
DEV_MODE = True
DEV_USER_ID = str(uuid.uuid4())

def get_current_user_dev(authorization: Optional[str] = Header(None)):
    """
    Development mode: Return mock user without Supabase
    """
    if DEV_MODE:
        # Return a mock user for development
        return {
            "id": DEV_USER_ID,
            "email": "dev@nutriplot.local",
            "full_name": "Dev User"
        }
    
    # Production mode would use proper Supabase auth
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # In production, validate token here
    return None
