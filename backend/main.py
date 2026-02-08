"""
NutriPlot AI - Backend API
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings

app = FastAPI(
    title="NutriPlot AI API",
    description="Agricultural field management and nutrient deficiency detection API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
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
    return {
        "status": "healthy",
        "service": "nutriplot-api"
    }

# TODO: Import and include routers here
# from routes import auth, fields, scans, prescriptions
# app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
# app.include_router(fields.router, prefix="/api/v1/fields", tags=["Fields"])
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
