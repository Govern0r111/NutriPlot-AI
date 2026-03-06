"""
Development Authentication Routes - Bypass Supabase
WARNING: FOR DEVELOPMENT ONLY - NOT FOR PRODUCTION
"""

from fastapi import APIRouter, status
from pydantic import BaseModel
import uuid

router = APIRouter()


class DevLoginRequest(BaseModel):
    email: str
    password: str


class DevUser(BaseModel):
    id: str
    email: str
    full_name: str
    avatar_url: str | None
    created_at: str


class DevTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    user: DevUser


@router.post(
    "/auth/dev-login", response_model=DevTokenResponse, status_code=status.HTTP_200_OK
)
async def dev_login(credentials: DevLoginRequest):
    """
    Development only: Login without Supabase
    Returns a mock token for testing
    """
    # Generate a simple dev token
    user_id = str(uuid.uuid4())
    dev_token = f"dev_token_{uuid.uuid4().hex}"

    return DevTokenResponse(
        access_token=dev_token,
        refresh_token=dev_token,
        expires_in=36000,  # 10 hours
        user=DevUser(
            id=user_id,
            email=credentials.email,
            full_name="Dev User",
            avatar_url=None,
            created_at="2024-01-01T00:00:00Z",
        ),
    )


@router.post(
    "/auth/dev-register",
    response_model=DevTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def dev_register(credentials: DevLoginRequest):
    """
    Development only: Register without Supabase
    Returns a mock token for testing
    """
    return await dev_login(credentials)
