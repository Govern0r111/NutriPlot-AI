"""
Configuration module for NutriPlot AI Backend
Manages environment variables and application settings
"""
from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path

# Always resolve .env relative to the project root (one level above this file)
_ROOT_ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")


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
    SUPABASE_JWT_SECRET: str = ""  # Used for local JWT validation (avoids outbound SSL)
    
    # Google OAuth Configuration
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    
    # CORS Configuration (Phase 13.1)
    # Comma-separated list of allowed origins from environment
    # e.g., "http://localhost:5173,http://localhost:3000,https://nutriplot.com"
    CORS_ORIGINS: str = ""
    CORS_ORIGIN_REGEX: str = r"^https://([a-zA-Z0-9-]+\.)*vercel\.app$"
    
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

    @property
    def cors_origin_regex(self) -> str | None:
        """Optional regex for dynamic frontend hosts (e.g., Vercel preview URLs)."""
        value = (self.CORS_ORIGIN_REGEX or "").strip()
        return value or None
    
    # Application Configuration
    APP_NAME: str = "NutriPlot AI API"
    DEBUG: bool = True
    
    # Storage Configuration
    STORAGE_BUCKET_SCANS: str = "leaf-scans"
    STORAGE_BUCKET_THUMBNAILS: str = "leaf-thumbnails"
    STORAGE_BUCKET_FIELDS: str = "field-images"
    
    # ML Model Configuration
    MODEL_PATH: str = "../ml/models/nutriplot_model_v1.h5"
    ML_MODEL_PATH: str = ""  # Optional alias for MODEL_PATH (kept for backward compatibility)
    MODEL_VERSION: str = "v1.0"
    CONFIDENCE_THRESHOLD: float = 0.7
    REQUIRE_REAL_MODEL: bool = False  # If True, do not allow placeholder model fallback

    @property
    def resolved_model_path(self) -> str:
        """Resolve model path robustly across local and Render working directories."""
        configured_path = (self.ML_MODEL_PATH or self.MODEL_PATH or "").strip()
        if not configured_path:
            configured_path = "../ml/models/nutriplot_model_v1.h5"

        path = Path(configured_path)
        if path.is_absolute():
            return str(path)

        backend_dir = Path(__file__).resolve().parent
        repo_root = backend_dir.parent

        candidates = [
            Path.cwd() / path,
            backend_dir / path,
            repo_root / path,
        ]

        for candidate in candidates:
            if candidate.exists():
                return str(candidate.resolve())

        return str((Path.cwd() / path).resolve())
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: str = ".jpg,.jpeg,.png"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Parse ALLOWED_EXTENSIONS from configuration"""
        if self.ALLOWED_EXTENSIONS:
            return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",") if ext.strip()]
        return [".jpg", ".jpeg", ".png"]
    
    # Logging Configuration (Phase 16.1)
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FORMAT: str = "json"  # json or text
    LOG_FILE: str = "logs/nutriplot.log"
    LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT: int = 5
    ENABLE_REQUEST_LOGGING: bool = True
    ENABLE_DB_LOGGING: bool = False  # Can be verbose, enable for debugging
    ENABLE_PERFORMANCE_LOGGING: bool = True
    
    # Monitoring Configuration (Phase 16.2)
    SENTRY_DSN: str = ""  # Sentry error tracking DSN
    SENTRY_ENVIRONMENT: str = "development"  # development, staging, production
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1  # 10% of transactions
    ENABLE_SENTRY: bool = False
    
    # Performance Monitoring
    SLOW_QUERY_THRESHOLD: float = 1.0  # Log queries slower than 1 second
    SLOW_REQUEST_THRESHOLD: float = 2.0  # Log requests slower than 2 seconds
    
    # Database Connection Pooling (Phase 18.1)
    DB_POOL_SIZE: int = 20  # Maximum number of connections in the pool
    DB_MAX_OVERFLOW: int = 10  # Maximum overflow connections beyond pool_size
    DB_POOL_TIMEOUT: int = 30  # Timeout in seconds to get connection from pool
    DB_POOL_RECYCLE: int = 3600  # Recycle connections after this many seconds
    DB_POOL_PRE_PING: bool = True  # Test connections before using
    
    # Caching Configuration (Phase 18.1)
    ENABLE_CACHING: bool = True  # Enable response caching
    CACHE_DEFAULT_TTL: int = 300  # Default cache TTL in seconds (5 minutes)
    CACHE_GEOJSON_TTL: int = 600  # GeoJSON cache TTL (10 minutes)
    
    # Response Compression (Phase 18.2)
    ENABLE_COMPRESSION: bool = True  # Enable gzip compression
    COMPRESSION_MINIMUM_SIZE: int = 1000  # Minimum response size to compress (bytes)
    
    class Config:
        env_file = _ROOT_ENV_PATH
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"  # Ignore VITE_* and any other non-backend vars in the global .env


# Global settings instance
settings = Settings()
