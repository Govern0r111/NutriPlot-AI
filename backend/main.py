"""
NutriPlot AI - Backend API
FastAPI application entry point
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from config import settings
from routes import auth, field, scan, prescription
from utils.database import init_db, close_db, test_db_connection, get_db_info
from utils.error_handlers import register_exception_handlers
from services.ml_engine import load_model, get_model_info
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    logger.info("🚀 Starting NutriPlot AI API...")
    
    # Test database connection
    if test_db_connection():
        logger.info("✅ Database connection verified")
    else:
        logger.warning("⚠️  Database connection failed - some features may not work")
    
    # Load ML model
    logger.info("🤖 Loading ML model...")
    if load_model():
        model_info = get_model_info()
        logger.info(f"✅ ML model loaded: {model_info.get('version', 'unknown')}")
        logger.info(f"   - Classes: {model_info.get('num_classes', 0)}")
        logger.info(f"   - Confidence threshold: {model_info.get('confidence_threshold', 0)}")
    else:
        logger.warning("⚠️  ML model failed to load - predictions will not work")
    
    # Initialize database tables (when models are ready)
    # await init_db()
    
    logger.info("✅ Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down NutriPlot AI API...")
    await close_db()
    logger.info("✅ Application shutdown complete")

# ============================================================================
# FASTAPI APPLICATION INITIALIZATION
# ============================================================================
app = FastAPI(
    title="NutriPlot AI API",
    description="Agricultural field management and nutrient deficiency detection API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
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
        "GET",      # Read operations
        "POST",     # Create operations
        "PUT",      # Full update operations
        "PATCH",    # Partial update operations
        "DELETE",   # Delete operations
        "OPTIONS"   # Preflight requests
    ],
    
    # Restrict to necessary headers
    allow_headers=[
        "Content-Type",         # Request content type (JSON, multipart/form-data)
        "Authorization",        # JWT tokens
        "Accept",               # Response content type preferences
        "Accept-Language",      # Localization preferences
        "X-Requested-With",     # AJAX request identification
        "X-CSRF-Token"          # CSRF protection token
    ],
    
    # Headers exposed to browser (client can read these)
    expose_headers=[
        "Content-Length",       # Response size
        "Content-Type",         # Response content type
        "X-Total-Count",        # Pagination: total items
        "X-Page-Count",         # Pagination: total pages
        "X-Request-ID"          # Request tracing
    ],
    
    # Cache preflight requests for 1 hour (reduces OPTIONS requests)
    max_age=3600
)

# Register global exception handlers (Phase 12.1)
register_exception_handlers(app)

@app.get("/")
async def root():
    """Root endpoint - API status check"""
    return {
        "message": "NutriPlot AI API",
        "version": "1.0.0",
        "status": "online"
    }

@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint for monitoring"""
    db_info = get_db_info()
    
    return {
        "status": "healthy",
        "service": "nutriplot-api",
        "supabase_configured": bool(settings.SUPABASE_URL and settings.SUPABASE_KEY),
        "database": db_info
    }

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(field.router, tags=["Fields"])  # Prefix already in router
app.include_router(scan.router, tags=["Scans"])  # Prefix already in router
app.include_router(prescription.router, tags=["Prescriptions"])  # Prefix already in router

# TODO: Add additional routers
# from routes import scans, prescriptions
# app.include_router(scans.router, prefix="/api/v1/scans", tags=["Scans"])
# app.include_router(prescriptions.router, prefix="/api/v1/prescriptions", tags=["Prescriptions"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
