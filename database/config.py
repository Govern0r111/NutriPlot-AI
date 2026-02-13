"""
Database Configuration Module
Handles database connection and configuration settings
"""
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class DatabaseConfig:
    """Database configuration settings"""
    
    # Supabase connection details
    SUPABASE_DB_HOST = os.getenv('SUPABASE_DB_HOST', '')
    SUPABASE_DB_PORT = os.getenv('SUPABASE_DB_PORT', '5432')
    SUPABASE_DB_NAME = os.getenv('SUPABASE_DB_NAME', 'postgres')
    SUPABASE_DB_USER = os.getenv('SUPABASE_DB_USER', 'postgres')
    SUPABASE_DB_PASSWORD = os.getenv('SUPABASE_DB_PASSWORD', '')
    
    # Supabase API details
    SUPABASE_URL = os.getenv('SUPABASE_URL', '')
    SUPABASE_ANON_KEY = os.getenv('SUPABASE_ANON_KEY', '')
    SUPABASE_SERVICE_KEY = os.getenv('SUPABASE_SERVICE_KEY', '')
    
    # Storage configuration
    STORAGE_BUCKET_SCANS = 'leaf-scans'
    STORAGE_BUCKET_THUMBNAILS = 'leaf-thumbnails'
    MAX_FILE_SIZE_MB = 10
    ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png']
    
    @classmethod
    def get_database_url(cls, driver='postgresql+psycopg2'):
        """
        Generate database URL for SQLAlchemy
        
        Args:
            driver: Database driver (default: postgresql+psycopg2)
            
        Returns:
            Database connection URL string
        """
        password = quote_plus(cls.SUPABASE_DB_PASSWORD)
        return (
            f"{driver}://{cls.SUPABASE_DB_USER}:{password}"
            f"@{cls.SUPABASE_DB_HOST}:{cls.SUPABASE_DB_PORT}/{cls.SUPABASE_DB_NAME}"
        )
    
    @classmethod
    def get_async_database_url(cls):
        """Generate async database URL for SQLAlchemy"""
        return cls.get_database_url(driver='postgresql+asyncpg')
    
    @classmethod
    def validate_config(cls):
        """Validate that required configuration is present"""
        required_vars = [
            'SUPABASE_DB_HOST',
            'SUPABASE_DB_PASSWORD',
            'SUPABASE_URL',
            'SUPABASE_SERVICE_KEY'
        ]
        
        missing = []
        for var in required_vars:
            if not getattr(cls, var):
                missing.append(var)
        
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}"
            )
        
        return True


# Connection pool settings
DATABASE_POOL_SIZE = int(os.getenv('DATABASE_POOL_SIZE', '5'))
DATABASE_MAX_OVERFLOW = int(os.getenv('DATABASE_MAX_OVERFLOW', '10'))
DATABASE_POOL_TIMEOUT = int(os.getenv('DATABASE_POOL_TIMEOUT', '30'))
DATABASE_POOL_RECYCLE = int(os.getenv('DATABASE_POOL_RECYCLE', '3600'))

# Query settings
DATABASE_ECHO = os.getenv('DATABASE_ECHO', 'false').lower() == 'true'
DATABASE_QUERY_TIMEOUT = int(os.getenv('DATABASE_QUERY_TIMEOUT', '30000'))  # milliseconds
