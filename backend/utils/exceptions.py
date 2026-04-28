"""
Custom Exception Classes
Defines application-specific exceptions for better error handling
"""

from typing import Any, Dict, Optional


class NutriPlotException(Exception):
    """Base exception class for NutriPlot AI"""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(NutriPlotException):
    """
    Raised when input validation fails
    HTTP 400 Bad Request
    """

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, status_code=400, details=details)


class AuthenticationError(NutriPlotException):
    """
    Raised when authentication fails (invalid/missing credentials)
    HTTP 401 Unauthorized
    """

    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=401, details=details)


class AuthorizationError(NutriPlotException):
    """
    Raised when user lacks permission for resource
    HTTP 403 Forbidden
    """

    def __init__(
        self,
        message: str = "Access forbidden",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=403, details=details)


class NotFoundError(NutriPlotException):
    """
    Raised when requested resource doesn't exist
    HTTP 404 Not Found
    """

    def __init__(
        self,
        message: str = "Resource not found",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=404, details=details)


class ConflictError(NutriPlotException):
    """
    Raised when resource conflict occurs (e.g., duplicate entry)
    HTTP 409 Conflict
    """

    def __init__(
        self,
        message: str = "Resource conflict",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=409, details=details)


class ServerError(NutriPlotException):
    """
    Raised when internal server error occurs
    HTTP 500 Internal Server Error
    """

    def __init__(
        self,
        message: str = "Internal server error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=500, details=details)


class ExternalServiceError(NutriPlotException):
    """
    Raised when external service (Supabase, ML model) fails
    HTTP 503 Service Unavailable
    """

    def __init__(
        self,
        message: str = "External service unavailable",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=503, details=details)


class RateLimitError(NutriPlotException):
    """
    Raised when rate limit is exceeded
    HTTP 429 Too Many Requests
    """

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message=message, status_code=429, details=details)
