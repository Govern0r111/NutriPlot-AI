"""
Database Connection and Session Management
SQLAlchemy setup for PostgreSQL with PostGIS support
"""
from sqlalchemy import create_engine, event, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from config import settings
import logging

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DB_POOL_SIZE,  # Maximum number of connections to maintain
    max_overflow=settings.DB_MAX_OVERFLOW,  # Maximum overflow connections beyond pool_size
    pool_timeout=settings.DB_POOL_TIMEOUT,  # Timeout in seconds for getting a connection
    pool_recycle=settings.DB_POOL_RECYCLE,  # Recycle connections after 1 hour
    pool_pre_ping=settings.DB_POOL_PRE_PING,  # Verify connections before using
    echo=settings.DEBUG,  # Log all SQL statements in debug mode
)

# Enable PostGIS extension on connection
@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Enable PostGIS extension when a new connection is created"""
    try:
        with dbapi_conn.cursor() as cursor:
            # Enable PostGIS if not already enabled
            cursor.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
            dbapi_conn.commit()
            logger.debug("PostGIS extension verified/enabled")
    except Exception as e:
        logger.warning(f"Could not enable PostGIS extension: {e}")


# Create SessionLocal class for database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

# Base class for all database models
Base = declarative_base()


def get_db() -> Session:
    """
    FastAPI dependency for getting database sessions
    
    Usage:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    
    Yields:
        Session: SQLAlchemy database session
        
    The session is automatically closed after the request completes
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    """
    Initialize database - create all tables
    Should be called on application startup
    """
    try:
        # Import all models here so they are registered with Base
        from models import User, Field, Scan
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


async def close_db():
    """
    Cleanup database connections
    Should be called on application shutdown
    """
    try:
        engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing database: {e}")


def test_db_connection() -> bool:
    """
    Test database connection
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        # Try to execute a simple query
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            
            if row and row[0] == 1:
                logger.info("✅ Database connection successful")
                
                # Check PostGIS extension
                result = conn.execute(
                    text("SELECT PostGIS_Version();")
                )
                version = result.fetchone()
                if version:
                    logger.info(f"✅ PostGIS version: {version[0]}")
                else:
                    logger.warning("⚠️  PostGIS extension not found")
                
                return True
            else:
                logger.error("❌ Database connection test failed")
                return False
                
    except Exception as e:
        logger.error(f"❌ Database connection error: {e}")
        return False


def get_db_info() -> dict:
    """
    Get database information for health checks
    
    Returns:
        dict: Database connection info
    """
    try:
        with engine.connect() as conn:
            # Get PostgreSQL version
            result = conn.execute(text("SELECT version();"))
            pg_version = result.fetchone()[0]
            
            # Get PostGIS version
            try:
                result = conn.execute(text("SELECT PostGIS_Version();"))
                postgis_version = result.fetchone()[0]
            except:
                postgis_version = "Not installed"
            
            # Get database name
            result = conn.execute(text("SELECT current_database();"))
            db_name = result.fetchone()[0]
            
            return {
                "status": "connected",
                "database": db_name,
                "postgresql_version": pg_version.split()[0] + " " + pg_version.split()[1],
                "postgis_version": postgis_version,
                "pool_size": engine.pool.size(),
                "pool_checked_out": engine.pool.checkedout(),
            }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


# Session context manager for manual use
class DatabaseSession:
    """
    Context manager for database sessions outside of FastAPI routes
    
    Usage:
        with DatabaseSession() as db:
            users = db.query(User).all()
    """
    def __init__(self):
        self.db = SessionLocal()
    
    def __enter__(self):
        return self.db
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.db.rollback()
        self.db.close()
