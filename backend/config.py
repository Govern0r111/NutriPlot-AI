"""
Configuration module for NutriPlot AI Backend
Manages environment variables and application settings
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database Configuration
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/nutriplot"
    
    # JWT Configuration
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # Supabase Configuration
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""
    
    # Google OAuth Configuration
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    
    # CORS Configuration (Phase 13.1)
    # Comma-separated list of allowed origins from environment
    # e.g., "http://localhost:5173,http://localhost:3000,https://nutriplot.com"
    CORS_ORIGINS: str = ""
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS_ORIGINS from environment or use defaults"""
        # Default origins for development
        default_origins = [
            "http://localhost:5173",  # Vite dev server (default frontend)
            "http://localhost:3000",  # Alternative dev server (Next.js, React)
            "http://localhost:8080",  # Alternative dev server
            "http://127.0.0.1:5173",  # Localhost alternative
            "http://127.0.0.1:3000",  # Localhost alternative
        ]
        
        # If CORS_ORIGINS is set in environment, parse it
        if self.CORS_ORIGINS:
            # Split comma-separated origins and strip whitespace
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        
        # Otherwise use defaults
        return default_origins
    
    # Application Configuration
    APP_NAME: str = "NutriPlot AI API"
    DEBUG: bool = True
    
    # Storage Configuration
    STORAGE_BUCKET_SCANS: str = "leaf-scans"
    STORAGE_BUCKET_THUMBNAILS: str = "leaf-thumbnails"
    
    # ML Model Configuration
    MODEL_PATH: str = "./models/nutriplot_model_v1.h5"
    MODEL_VERSION: str = "v1.0"
    CONFIDENCE_THRESHOLD: float = 0.7
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: str = ".jpg,.jpeg,.png"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Parse ALLOWED_EXTENSIONS from configuration"""
        if self.ALLOWED_EXTENSIONS:
            return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",") if ext.strip()]
        return [".jpg", ".jpeg", ".png"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
