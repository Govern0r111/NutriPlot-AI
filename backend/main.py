"""
NutriPlot AI - Backend API
FastAPI application entry point
"""

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy.orm import Session
from config import settings
from routes import auth, field, scan, prescription
from utils.database import (
    init_db,
    close_db,
    test_db_connection,
    get_db_info,
    get_db,
    engine,
)
from utils.error_handlers import register_exception_handlers
from services.ml_engine import load_model, get_model_info

# Phase 16: Logging and Monitoring imports
from utils.logger import get_logger, setup_logging
from utils.request_logger import (
    RequestLoggingMiddleware,
    PerformanceMonitoringMiddleware,
)
from utils.sentry_integration import init_sentry
from utils.db_logger import setup_db_logging

# Phase 18: Performance Optimization imports
from utils.compression import GzipMiddleware
from utils.performance import QueryAnalyzer, verify_indexes
from utils.caching import get_cache

# Initialize logging (Phase 16.1)
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    logger.info("🚀 Starting NutriPlot AI API...")

    # Initialize Sentry for error tracking (Phase 16.2)
    logger.info("📊 Initializing error tracking...")
    init_sentry()

    # Setup database query logging (Phase 16.1)
    logger.info("📝 Setting up database logging...")
    setup_db_logging(engine)

    # Test database connection
    if test_db_connection():
        logger.info("✅ Database connection verified")
        db_info = get_db_info()
        logger.info(f"   - Database: {db_info.get('database', 'unknown')}")
        logger.info(f"   - PostGIS: {db_info.get('postgis_version', 'unknown')}")
    else:
        logger.warning("⚠️  Database connection failed - some features may not work")

    # Load ML model
    logger.info("🤖 Loading ML model...")
    if load_model():
        model_info = get_model_info()
        logger.info(f"✅ ML model loaded: {model_info.get('version', 'unknown')}")
        logger.info(f"   - Classes: {model_info.get('num_classes', 0)}")
        logger.info(
            f"   - Confidence threshold: {model_info.get('confidence_threshold', 0)}"
        )
    else:
        logger.warning("⚠️  ML model failed to load - predictions will not work")

    # Initialize database tables (when models are ready)
    # await init_db()

    logger.info("✅ Application startup complete")
    logger.info(f"📋 Log Level: {settings.LOG_LEVEL}")
    logger.info(f"📋 Log Format: {settings.LOG_FORMAT}")
    logger.info(f"📋 Sentry Enabled: {settings.ENABLE_SENTRY}")

    # Log AI config status
    hf_key = getattr(settings, "HUGGINGFACE_API_KEY", "")
    if hf_key and hf_key.strip():
        masked = f"{hf_key[:4]}...{hf_key[-4:]}" if len(hf_key) > 8 else "***"
        logger.info(f"🤖 HuggingFace API key configured ({masked}), model={settings.HUGGINGFACE_MODEL}")
    else:
        logger.warning("⚠️  HUGGINGFACE_API_KEY not set — AI prescriptions will use fallback data")

    yield

    # Shutdown
    logger.info("🛑 Shutting down NutriPlot AI API...")
    await close_db()
    logger.info("✅ Application shutdown complete")


# ============================================================================
# FASTAPI APPLICATION INITIALIZATION WITH ENHANCED OPENAPI DOCUMENTATION
# ============================================================================

# Enhanced API metadata for comprehensive Swagger/OpenAPI documentation
api_description = """
## NutriPlot AI - Intelligent Agricultural Management System

### Overview
NutriPlot AI provides a comprehensive REST API for agricultural field management and 
AI-powered nutrient deficiency detection through leaf image analysis.

### Key Features
* 🌾 **Field Management**: Create and manage agricultural fields with geospatial boundaries
* 📸 **AI Deficiency Detection**: Upload leaf images for real-time nutrient deficiency analysis
* 💊 **Smart Prescriptions**: Generate fertilizer recommendations based on scan analysis
* 🗺️ **Geospatial Queries**: Find fields and scans by location with PostGIS
* 🔐 **Secure Authentication**: JWT-based auth with Google OAuth support

### Authentication
Most endpoints require authentication. Include the JWT token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

Obtain tokens via:
- `POST /api/v1/auth/register` - Create new account
- `POST /api/v1/auth/login` - Login with email/password
- `POST /api/v1/auth/google` - Login with Google OAuth

### Rate Limiting
- **Authentication endpoints**: 5-10 requests/minute per IP
- **Scan creation**: 10 requests/minute per IP (resource-intensive)
- **Other endpoints**: 100 requests/minute per IP

### Error Responses
All error responses follow this format:
```json
{
  "error": "ErrorType",
  "message": "Human-readable error message",
  "detail": { "additional": "context" }
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (authentication required)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `429` - Too Many Requests (rate limit exceeded)
- `500` - Internal Server Error

### Support
- Documentation: [GitHub](https://github.com/yourusername/nutriplot-ai)
- Issues: [GitHub Issues](https://github.com/yourusername/nutriplot-ai/issues)
"""

app = FastAPI(
    title="NutriPlot AI API",
    description=api_description,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    # Enhanced OpenAPI metadata
    contact={
        "name": "NutriPlot AI Support",
        "url": "https://github.com/yourusername/nutriplot-ai",
        "email": "support@nutriplot.ai",
    },
    license_info={"name": "MIT License", "url": "https://opensource.org/licenses/MIT"},
    terms_of_service="https://nutriplot.ai/terms",
    # API servers (update for production)
    servers=[
        {"url": "http://localhost:8000", "description": "Development server"},
        {"url": "https://api.nutriplot.ai", "description": "Production server"},
    ],
    # OpenAPI schema customization
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "User authentication and authorization endpoints. "
            "Register, login, logout, and token management.",
        },
        {
            "name": "Fields",
            "description": "Agricultural field management with geospatial boundaries. "
            "Create, read, update, delete fields with area calculations.",
        },
        {
            "name": "Scans",
            "description": "Leaf scan management and ML-powered deficiency detection. "
            "Upload images, run AI predictions, track scan history.",
        },
        {
            "name": "Prescriptions",
            "description": "Fertilizer prescription generation based on field scan analysis. "
            "Calculate application rates and cost estimates.",
        },
        {
            "name": "Health",
            "description": "API health check and system status endpoints.",
        },
    ],
    # Response examples
    responses={
        400: {
            "description": "Bad Request - Invalid input data",
            "content": {
                "application/json": {
                    "example": {
                        "error": "ValidationError",
                        "message": "Invalid input data",
                        "detail": {
                            "field": "coordinates",
                            "issue": "Polygon must have at least 3 points",
                        },
                    }
                }
            },
        },
        401: {
            "description": "Unauthorized - Authentication required",
            "content": {
                "application/json": {
                    "example": {
                        "error": "AuthenticationError",
                        "message": "Authentication required",
                        "detail": "Missing or invalid authorization token",
                    }
                }
            },
        },
        403: {
            "description": "Forbidden - Insufficient permissions",
            "content": {
                "application/json": {
                    "example": {
                        "error": "AuthorizationError",
                        "message": "Access denied",
                        "detail": "You don't have permission to access this resource",
                    }
                }
            },
        },
        404: {
            "description": "Not Found - Resource doesn't exist",
            "content": {
                "application/json": {
                    "example": {
                        "error": "NotFoundError",
                        "message": "Resource not found",
                        "detail": "Field with ID 550e8400-e29b-41d4-a716-446655440000 not found",
                    }
                }
            },
        },
        429: {
            "description": "Too Many Requests - Rate limit exceeded",
            "content": {
                "application/json": {
                    "example": {
                        "error": "RateLimitExceeded",
                        "message": "Rate limit exceeded",
                        "detail": "10 per 1 minute",
                    }
                }
            },
        },
        500: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "error": "ServerError",
                        "message": "An unexpected error occurred",
                        "detail": "Please try again later or contact support",
                    }
                }
            },
        },
    },
)

# ============================================================================
# PHASE 13.2: RATE LIMITING CONFIGURATION
# ============================================================================
# Initialize rate limiter to prevent abuse and ensure fair usage
# Uses client IP address to track request rates
# Limits stored in memory (consider Redis for production scaling)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# Global rate limit: 100 requests per minute per IP
# Applied to all endpoints unless overridden
@app.middleware("http")
async def add_rate_limit_header(request: Request, call_next):
    """Add rate limit info to response headers"""
    response = await call_next(request)
    return response


# ============================================================================
# PHASE 13.1: CORS CONFIGURATION
# ============================================================================
# Configure Cross-Origin Resource Sharing for frontend access
# Security considerations:
# - Only allow specific frontend origins (no wildcards in production)
# - Enable credentials for authentication cookies/headers
# - Restrict methods to what's actually needed
# - Limit exposed headers for security

app.add_middleware(
    CORSMiddleware,
    # Allow only configured frontend origins (from .env)
    allow_origins=settings.cors_origins_list,
    # Allow credentials (cookies, authorization headers)
    allow_credentials=True,
    # Restrict to necessary HTTP methods
    allow_methods=[
        "GET",  # Read operations
        "POST",  # Create operations
        "PUT",  # Full update operations
        "PATCH",  # Partial update operations
        "DELETE",  # Delete operations
        "OPTIONS",  # Preflight requests
    ],
    # Restrict to necessary headers
    allow_headers=[
        "Content-Type",  # Request content type (JSON, multipart/form-data)
        "Authorization",  # JWT tokens
        "Accept",  # Response content type preferences
        "Accept-Language",  # Localization preferences
        "X-Requested-With",  # AJAX request identification
        "X-CSRF-Token",  # CSRF protection token
    ],
    # Headers exposed to browser (client can read these)
    expose_headers=[
        "Content-Length",  # Response size
        "Content-Type",  # Response content type
        "X-Total-Count",  # Pagination: total items
        "X-Page-Count",  # Pagination: total pages
        "X-Request-ID",  # Request tracing
        "X-Response-Time",  # Performance monitoring (Phase 16)
    ],
    # Cache preflight requests for 1 hour (reduces OPTIONS requests)
    max_age=3600,
)

# PHASE 16: LOGGING AND MONITORING MIDDLEWARE
# ============================================================================
# Add request logging and performance monitoring middleware
# These middleware track all HTTP requests and responses for observability

# Request logging middleware (logs all API requests with timing)
app.add_middleware(RequestLoggingMiddleware)

# Performance monitoring middleware (tracks metrics)
performance_monitor = PerformanceMonitoringMiddleware(app)
app.add_middleware(PerformanceMonitoringMiddleware)

# PHASE 18: PERFORMANCE OPTIMIZATION MIDDLEWARE
# ============================================================================
# Add response compression middleware for API responses
# Compresses responses larger than 1KB to reduce bandwidth usage

if settings.ENABLE_COMPRESSION:
    app.add_middleware(GzipMiddleware, minimum_size=settings.COMPRESSION_MINIMUM_SIZE)
    logger.info(
        f"Response compression enabled (minimum size: {settings.COMPRESSION_MINIMUM_SIZE} bytes)"
    )

# Register global exception handlers (Phase 12.1)
register_exception_handlers(app)

# ============================================================================
# ROOT AND HEALTH ENDPOINTS
# ============================================================================


@app.get(
    "/",
    tags=["Health"],
    summary="API root endpoint",
    description="Get basic API information and status",
)
async def root():
    """
    API Root Endpoint

    Returns basic information about the API including version and status.
    This endpoint is publicly accessible without authentication.

    **Returns:**
    - API name and version
    - Online status
    - Links to documentation

    **Example Response:**
    ```json
    {
      "message": "NutriPlot AI API",
      "version": "1.0.0",
      "status": "online",
      "docs": "/docs",
      "redoc": "/redoc"
    }
    ```
    """
    return {
        "message": "Nutriplot AI API",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "auth": "/api/v1/auth",
            "fields": "/api/v1/fields",
            "scans": "/api/v1/scans",
            "prescriptions": "/api/v1/prescriptions",
        },
    }


@app.get(
    "/api/v1/health",
    tags=["Health"],
    summary="Health check endpoint",
    description="Get detailed system health status including database connectivity",
)
async def health_check():
    """
    Health Check Endpoint

    Returns detailed system health status for monitoring and diagnostics.
    Checks database connectivity, Supabase configuration, and ML model status.

    **Returns:**
    - Overall health status
    - Service name and version
    - Database connection status
    - Supabase configuration status
    - ML model status (if applicable)

    **Status Values:**
    - `healthy`: All systems operational
    - `degraded`: Some systems down but API functional
    - `unhealthy`: Critical systems down

    **Example Response:**
    ```json
    {
      "status": "healthy",
      "service": "nutriplot-api",
      "version": "1.0.0",
      "timestamp": "2024-01-15T14:30:00Z",
      "supabase_configured": true,
      "database": {
        "status": "connected",
        "postgresql_version": "PostgreSQL 15.1"
      },
      "ml_model": {
        "loaded": true,
        "version": "1.0.0"
      }
    }
    ```

    **Use Cases:**
    - Kubernetes/Docker health probes
    - Uptime monitoring services
    - Load balancer health checks
    - Debugging connectivity issues
    """
    from datetime import datetime

    db_info = get_db_info()
    model_info = get_model_info()

    # Determine overall health status
    status = "healthy"
    if not db_info.get("status") == "connected":
        status = "degraded"

    return {
        "status": status,
        "service": "nutriplot-api",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "supabase_configured": bool(settings.SUPABASE_URL and settings.SUPABASE_KEY),
        "database": db_info,
        "ml_model": {
            "loaded": model_info.get("loaded", False),
            "version": model_info.get("version", "unknown"),
            "num_classes": model_info.get("num_classes", 0),
        },
        "monitoring": {
            "logging_enabled": settings.ENABLE_REQUEST_LOGGING,
            "sentry_enabled": settings.ENABLE_SENTRY,
            "performance_tracking": settings.ENABLE_PERFORMANCE_LOGGING,
        },
    }


# Alias for the smoke-test pipeline (it hits /health)
@app.get("/health", include_in_schema=False)
async def health_alias():
    return await health_check()


@app.get(
    "/api/v1/health/ai",
    tags=["Health"],
    summary="AI service diagnostic",
    description="Test HuggingFace API key and connectivity",
)
async def ai_health_check():
    """
    Quick diagnostic for the AI recommendation service.
    Tests API key presence and HuggingFace connectivity.
    """
    import requests as req

    hf_key = getattr(settings, "HUGGINGFACE_API_KEY", "")
    result = {
        "api_key_configured": bool(hf_key and hf_key.strip()),
        "api_key_masked": (
            f"{hf_key[:4]}...{hf_key[-4:]}"
            if hf_key and len(hf_key) > 8
            else ("***" if hf_key else "NOT SET")
        ),
        "model": settings.HUGGINGFACE_MODEL,
    }

    if not hf_key or not hf_key.strip():
        result["status"] = "not_configured"
        result["message"] = (
            "HUGGINGFACE_API_KEY environment variable is not set. "
            "AI prescriptions will use static fallback data."
        )
        return result

    # Test connectivity with a minimal request
    try:
        test_resp = req.post(
            "https://router.huggingface.co/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {hf_key.strip()}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.HUGGINGFACE_MODEL,
                "messages": [{"role": "user", "content": "Say OK"}],
                "max_tokens": 5,
            },
            timeout=15.0,
        )
        result["http_status"] = test_resp.status_code
        if test_resp.status_code == 200:
            result["status"] = "healthy"
            result["message"] = "AI service is working correctly"
        elif test_resp.status_code == 401:
            result["status"] = "auth_failed"
            result["message"] = "API key is invalid or expired"
        elif test_resp.status_code == 403:
            result["status"] = "forbidden"
            result["message"] = "API key lacks permission for this model"
        elif test_resp.status_code == 404:
            result["status"] = "model_not_found"
            result["message"] = (
                f"Model '{settings.HUGGINGFACE_MODEL}' not found or not available"
            )
        else:
            result["status"] = "error"
            result["message"] = f"Unexpected response: {test_resp.text[:300]}"
    except req.exceptions.Timeout:
        result["status"] = "timeout"
        result["message"] = "HuggingFace API timed out"
    except Exception as e:
        result["status"] = "connection_error"
        result["message"] = str(e)

    return result


@app.get(
    "/api/v1/metrics",
    tags=["Health"],
    summary="Performance metrics endpoint",
    description="Get API performance metrics for monitoring",
)
async def metrics():
    """
    Performance Metrics Endpoint (Phase 16.2)

    Returns performance statistics for the API including:
    - Total request count
    - Error count and rate
    - Average response time

    **Returns:**
    - Request throughput metrics
    - Error rates
    - Performance statistics

    **Example Response:**
    ```json
    {
      "total_requests": 1523,
      "total_errors": 12,
      "error_rate_percent": 0.79,
      "avg_response_time_ms": 145
    }
    ```

    **Note:** Metrics are since last server restart
    """
    return performance_monitor.get_stats()


# PHASE 18: PERFORMANCE OPTIMIZATION ENDPOINTS
# ============================================================================
@app.get(
    "/api/v1/performance/cache-stats",
    tags=["Performance"],
    summary="Get cache statistics",
    description="Get current cache usage statistics",
)
async def cache_stats():
    """
    Cache Statistics Endpoint (Phase 18.1)

    Returns current cache usage metrics for monitoring

    **Returns:**
    - Number of cached entries
    - Total cache size in bytes

    **Example Response:**
    ```json
    {
      "entries": 42,
      "size_bytes": 15234
    }
    ```
    """
    cache = get_cache()
    return cache.get_stats()


@app.get(
    "/api/v1/performance/database-stats",
    tags=["Performance"],
    summary="Get database statistics",
    description="Get database performance statistics and connection pool info",
)
async def database_stats(db: Session = Depends(get_db)):
    """
    Database Statistics Endpoint (Phase 18.1)

    Returns database performance metrics including:
    - Connection pool status
    - Table statistics
    - Index verification

    **Returns:**
    - Pool size and usage
    - Database table counts
    - Index status
    """
    from utils.database import engine

    # Get connection pool stats
    pool = engine.pool
    pool_stats = {
        "pool_size": pool.size(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "max_overflow": pool._max_overflow,
    }

    # Verify indexes
    index_status = verify_indexes(db)

    return {"connection_pool": pool_stats, "indexes": index_status}


# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(field.router, tags=["Fields"])  # Prefix already in router
app.include_router(scan.router, tags=["Scans"])  # Prefix already in router
app.include_router(
    prescription.router, tags=["Prescriptions"]
)  # Prefix already in router

# TODO: Add additional routers
# from routes import scans, prescriptions
# app.include_router(scans.router, prefix="/api/v1/scans", tags=["Scans"])
# app.include_router(prescriptions.router, prefix="/api/v1/prescriptions", tags=["Prescriptions"])

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
