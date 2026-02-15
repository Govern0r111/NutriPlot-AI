"""
Request logging middleware for FastAPI

Logs all incoming HTTP requests with timing, status codes, and user context.

Phase 16.1: Request logging infrastructure
"""
import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from utils.logger import get_logger, create_logger_with_context
from config import settings

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all HTTP requests and responses.
    
    Features:
    - Generates unique request ID for correlation
    - Logs request method, path, query params
    - Logs response status code and duration
    - Includes user  ID if authenticated
    - Detects slow requests
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details"""
        
        # Skip logging for health checks and docs
        if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Add request ID to request state for use in endpoints
        request.state.request_id = request_id
        
        # Extract user ID if available
        user_id = None
        if hasattr(request.state, "user"):
            user_id = getattr(request.state.user, "id", None)
        
        # Create logger with context
        request_logger = create_logger_with_context(
            __name__,
            request_id=request_id,
            user_id=user_id,
            path=request.url.path,
            method=request.method
        )
        
        # Log incoming request
        if settings.ENABLE_REQUEST_LOGGING:
            request_logger.info(
                f"{request.method} {request.url.path}",
                extra={
                    "query_params": dict(request.query_params),
                    "client_host": request.client.host if request.client else None,
                    "user_agent": request.headers.get("user-agent", "unknown")
                }
            )
        
        # Process request and measure time
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            # Log response
            if settings.ENABLE_REQUEST_LOGGING:
                log_method = request_logger.info
                
                # Use WARNING for slow requests
                if duration_ms > settings.SLOW_REQUEST_THRESHOLD * 1000:
                    log_method = request_logger.warning
                
                # Use ERROR for error responses
                if response.status_code >= 400:
                    log_method = request_logger.error if response.status_code >= 500 else request_logger.warning
                
                log_method(
                    f"{request.method} {request.url.path} - {response.status_code}",
                    extra={
                        "status_code": response.status_code,
                        "duration_ms": duration_ms
                    }
                )
            
            # Log slow requests separately
            if settings.ENABLE_PERFORMANCE_LOGGING and duration_ms > settings.SLOW_REQUEST_THRESHOLD * 1000:
                request_logger.warning(
                    f"Slow request detected: {duration_ms}ms",
                    extra={"threshold_ms": settings.SLOW_REQUEST_THRESHOLD * 1000}
                )
            
            return response
        
        except Exception as e:
            # Calculate duration even for errors
            duration_ms = int((time.time() - start_time) * 1000)
            
            # Log exception
            request_logger.error(
                f"Request failed: {str(e)}",
                extra={
                    "duration_ms": duration_ms,
                    "exception_type": type(e).__name__
                },
                exc_info=True
            )
            
            # Re-raise to let FastAPI handle it
            raise


class PerformanceMonitoringMiddleware(BaseHTTPMiddleware):
    """
    Middleware for monitoring application performance.
    
    Tracks:
    - Request throughput
    - Response times
    - Error rates
    """
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.request_count = 0
        self.error_count = 0
        self.total_response_time = 0.0
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Monitor request performance"""
        start_time = time.time()
        
        try:
            response = await call_next(request)
            
            # Track metrics
            self.request_count += 1
            duration = time.time() - start_time
            self.total_response_time += duration
            
            if response.status_code >= 400:
                self.error_count += 1
            
            # Add performance headers
            response.headers["X-Response-Time"] = f"{int(duration * 1000)}ms"
            
            return response
        
        except Exception as e:
            self.request_count += 1
            self.error_count += 1
            raise
    
    def get_stats(self) -> dict:
        """Get performance statistics"""
        avg_response_time = (
            self.total_response_time / self.request_count
            if self.request_count > 0
            else 0
        )
        
        error_rate = (
            (self.error_count / self.request_count * 100)
            if self.request_count > 0
            else 0
        )
        
        return {
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate_percent": round(error_rate, 2),
            "avg_response_time_ms": int(avg_response_time * 1000)
        }
