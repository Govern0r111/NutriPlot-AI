"""Pydantic schemas package"""

# Authentication schemas
from schemas.auth import (
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
    TokenResponse,
    GoogleAuthRequest,
    RefreshTokenRequest,
    PasswordResetRequest,
    MessageResponse,
)

# Field schemas
from schemas.field import (
    FieldCreate,
    FieldUpdate,
    FieldResponse,
    FieldListItem,
    FieldListResponse,
    FieldStatistics,
    CoordinatePair,
)

# Scan schemas
from schemas.scan import (
    ScanCreate,
    ScanUpdate,
    ScanResponse,
    ScanListItem,
    ScanListResponse,
    ScanFilterParams,
    ScanStatistics,
    LocationPoint,
    DiagnosisResult,
)

# Prescription schemas
from schemas.prescription import (
    PrescriptionRequest,
    PrescriptionResponse,
    PrescriptionSummary,
    FertilizerRecommendation,
    DeficiencyAnalysis,
)

# Common schemas
from schemas.common import (
    PaginationParams,
    ErrorResponse,
    SuccessResponse,
    DeleteResponse,
    HealthResponse,
    SortParams,
    DateRangeFilter,
)

__all__ = [
    # Auth
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserUpdate",
    "TokenResponse",
    "GoogleAuthRequest",
    "RefreshTokenRequest",
    "PasswordResetRequest",
    "MessageResponse",
    # Field
    "FieldCreate",
    "FieldUpdate",
    "FieldResponse",
    "FieldListItem",
    "FieldListResponse",
    "FieldStatistics",
    "CoordinatePair",
    # Scan
    "ScanCreate",
    "ScanUpdate",
    "ScanResponse",
    "ScanListItem",
    "ScanListResponse",
    "ScanFilterParams",
    "ScanStatistics",
    "LocationPoint",
    "DiagnosisResult",
    # Prescription
    "PrescriptionRequest",
    "PrescriptionResponse",
    "PrescriptionSummary",
    "FertilizerRecommendation",
    "DeficiencyAnalysis",
    # Common
    "PaginationParams",
    "ErrorResponse",
    "SuccessResponse",
    "DeleteResponse",
    "HealthResponse",
    "SortParams",
    "DateRangeFilter",
]
