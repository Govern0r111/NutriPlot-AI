"""
NutriPlot AI - Backend API
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from config import settings
from routes import auth, field, scan, prescription
from utils.database import init_db, close_db, test_db_connection, get_db_info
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

app = FastAPI(
    title="NutriPlot AI API",
    description="Agricultural field management and nutrient deficiency detection API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
