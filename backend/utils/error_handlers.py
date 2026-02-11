"""
Global Exception Handlers
Centralized error handling for consistent error responses
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, OperationalError
from pydantic import ValidationError as PydanticValidationError
import logging
from datetime import datetime
from typing import Union

from utils.exceptions import (
    NutriPlotException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ConflictError,
    ServerError,
    ExternalServiceError,
    RateLimitError
)

logger = logging.getLogger(__name__)


def format_error_response(
    status_code: int,
    message: str,
    error_type: str,
    details: dict = None,
    path: str = None
) -> dict:
    """
    Format consistent error response structure
    
    Args:
        status_code: HTTP status code
        message: Error message
        error_type: Type of error
        details: Additional error details
        path: Request path where error occurred
        
    Returns:
        Formatted error response dictionary
    """
    response = {
        "success": False,
        "error": {
            "type": error_type,
            "message": message,
            "status_code": status_code,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    }
    
    if details:
        response["error"]["details"] = details
    
    if path:
        response["error"]["path"] = path
    
    return response


async def nutriplot_exception_handler(request: Request, exc: NutriPlotException) -> JSONResponse:
    """
    Handler for custom NutriPlot exceptions
    """
    logger.warning(
        f"{exc.__class__.__name__}: {exc.message} "
        f"[Path: {request.url.path}] [Status: {exc.status_code}]"
    )
    
    error_response = format_error_response(
        status_code=exc.status_code,
        message=exc.message,
        error_type=exc.__class__.__name__,
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )


async def validation_exception_handler(request: Request, exc: Union[RequestValidationError, PydanticValidationError]) -> JSONResponse:
    """
    Handler for Pydantic/FastAPI validation errors (400)
    """
    # Extract validation errors
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(f"Validation error: {errors} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_400_BAD_REQUEST,
        message="Input validation failed",
        error_type="ValidationError",
        details={"validation_errors": errors},
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response
    )


async def authentication_exception_handler(request: Request, exc: AuthenticationError) -> JSONResponse:
    """
    Handler for authentication errors (401)
    """
    logger.warning(f"Authentication failed: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_401_UNAUTHORIZED,
        message=exc.message,
        error_type="AuthenticationError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content=error_response,
        headers={"WWW-Authenticate": "Bearer"}
    )


async def authorization_exception_handler(request: Request, exc: AuthorizationError) -> JSONResponse:
    """
    Handler for authorization errors (403)
    """
    logger.warning(f"Authorization failed: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_403_FORBIDDEN,
        message=exc.message,
        error_type="AuthorizationError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content=error_response
    )


async def not_found_exception_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    """
    Handler for not found errors (404)
    """
    logger.info(f"Resource not found: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_404_NOT_FOUND,
        message=exc.message,
        error_type="NotFoundError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response
    )


async def conflict_exception_handler(request: Request, exc: ConflictError) -> JSONResponse:
    """
    Handler for conflict errors (409)
    """
    logger.warning(f"Resource conflict: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_409_CONFLICT,
        message=exc.message,
        error_type="ConflictError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=error_response
    )


async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    """
    Handler for database integrity errors (e.g., duplicate key, foreign key violation)
    """
    logger.error(f"Database integrity error: {str(exc)} [Path: {request.url.path}]")
    
    # Parse common integrity errors
    error_msg = str(exc.orig) if hasattr(exc, 'orig') else str(exc)
    
    if "duplicate key" in error_msg.lower() or "unique constraint" in error_msg.lower():
        message = "Resource already exists"
        status_code = status.HTTP_409_CONFLICT
    elif "foreign key" in error_msg.lower():
        message = "Referenced resource does not exist"
        status_code = status.HTTP_400_BAD_REQUEST
    else:
        message = "Database constraint violation"
        status_code = status.HTTP_400_BAD_REQUEST
    
    error_response = format_error_response(
        status_code=status_code,
        message=message,
        error_type="DatabaseError",
        details={"database_error": error_msg},
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error_response
    )


async def operational_error_handler(request: Request, exc: OperationalError) -> JSONResponse:
    """
    Handler for database operational errors (connection issues, etc.)
    """
    logger.error(f"Database operational error: {str(exc)} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        message="Database service unavailable",
        error_type="DatabaseError",
        details={"error": "Database connection failed. Please try again later."},
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=error_response
    )


async def server_exception_handler(request: Request, exc: ServerError) -> JSONResponse:
    """
    Handler for internal server errors (500)
    """
    logger.error(f"Internal server error: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=exc.message,
        error_type="ServerError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Fallback handler for uncaught exceptions
    """
    logger.error(
        f"Unhandled exception: {exc.__class__.__name__}: {str(exc)} "
        f"[Path: {request.url.path}]",
        exc_info=True
    )
    
    error_response = format_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="An unexpected error occurred",
        error_type="InternalServerError",
        details={"error": str(exc)},
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response
    )


async def rate_limit_exception_handler(request: Request, exc: RateLimitError) -> JSONResponse:
    """
    Handler for rate limit errors (429)
    """
    logger.warning(f"Rate limit exceeded: {exc.message} [Path: {request.url.path}]")
    
    error_response = format_error_response(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        message=exc.message,
        error_type="RateLimitError",
        details=exc.details,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content=error_response,
        headers={"Retry-After": "60"}
    )


def register_exception_handlers(app):
    """
    Register all exception handlers with FastAPI app
    
    Usage:
        from utils.error_handlers import register_exception_handlers
        register_exception_handlers(app)
    """
    # Custom NutriPlot exceptions
    app.add_exception_handler(NutriPlotException, nutriplot_exception_handler)
    app.add_exception_handler(ValidationError, nutriplot_exception_handler)
    app.add_exception_handler(AuthenticationError, authentication_exception_handler)
    app.add_exception_handler(AuthorizationError, authorization_exception_handler)
    app.add_exception_handler(NotFoundError, not_found_exception_handler)
    app.add_exception_handler(ConflictError, conflict_exception_handler)
    app.add_exception_handler(ServerError, server_exception_handler)
    app.add_exception_handler(RateLimitError, rate_limit_exception_handler)
    
    # Pydantic/FastAPI validation errors
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(PydanticValidationError, validation_exception_handler)
    
    # Database errors
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(OperationalError, operational_error_handler)
    
    # Fallback for uncaught exceptions
    app.add_exception_handler(Exception, generic_exception_handler)
    
    logger.info("✓ Exception handlers registered")
