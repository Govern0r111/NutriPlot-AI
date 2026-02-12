"""
Database query logging and performance monitoring

Tracks slow queries and database operations for optimization.

Phase 16.1: Database logging
"""
import time
from typing import Optional
from functools import wraps
from sqlalchemy import event
from sqlalchemy.engine import Engine
from utils.logger import get_logger
from config import settings

logger = get_logger(__name__)


def setup_db_logging(engine: Engine):
    """
    Set up SQLAlchemy event listeners for query logging.
    
    Args:
        engine: SQLAlchemy engine instance
    """
    
    @event.listens_for(engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        """Log query start time"""
        conn.info.setdefault("query_start_time", []).append(time.time())
        
        if settings.ENABLE_DB_LOGGING:
            logger.debug(
                f"Executing query",
                extra={
                    "query": statement[:200],  # Truncate long queries
                    "parameters": str(parameters)[:100] if parameters else None
                }
            )
    
    @event.listens_for(engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        """Log query completion and duration"""
        start_times = conn.info.get("query_start_time", [])
        
        if start_times:
            duration = time.time() - start_times.pop()
            duration_ms = int(duration * 1000)
            
            # Log slow queries
            if duration > settings.SLOW_QUERY_THRESHOLD:
                logger.warning(
                    f"Slow query detected: {duration_ms}ms",
                    extra={
                        "query": statement[:200],
                        "duration_ms": duration_ms,
                        "threshold_ms": int(settings.SLOW_QUERY_THRESHOLD * 1000)
                    }
                )
            elif settings.ENABLE_DB_LOGGING:
                logger.debug(
                    f"Query completed in {duration_ms}ms",
                    extra={"duration_ms": duration_ms}
                )


def log_db_operation(operation_name: str):
    """
    Decorator to log database operations.
    
    Args:
        operation_name: Name of the operation (e.g., "create_field", "get_scans")
        
    Example:
        @log_db_operation("create_field")
        def create_field(db, data):
            ...
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            operation_logger = logger
            
            try:
                operation_logger.info(f"Starting DB operation: {operation_name}")
                result = await func(*args, **kwargs)
                
                duration_ms = int((time.time() - start_time) * 1000)
                operation_logger.info(
                    f"DB operation completed: {operation_name}",
                    extra={"duration_ms": duration_ms}
                )
                
                return result
            
            except Exception as e:
                duration_ms = int((time.time() - start_time) * 1000)
                operation_logger.error(
                    f"DB operation failed: {operation_name}",
                    extra={
                        "duration_ms": duration_ms,
                        "error": str(e)
                    },
                    exc_info=True
                )
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            operation_logger = logger
            
            try:
                operation_logger.info(f"Starting DB operation: {operation_name}")
                result = func(*args, **kwargs)
                
                duration_ms = int((time.time() - start_time) * 1000)
                operation_logger.info(
                    f"DB operation completed: {operation_name}",
                    extra={"duration_ms": duration_ms}
                )
                
                return result
            
            except Exception as e:
                duration_ms = int((time.time() - start_time) * 1000)
                operation_logger.error(
                    f"DB operation failed: {operation_name}",
                    extra={
                        "duration_ms": duration_ms,
                        "error": str(e)
                    },
                    exc_info=True
                )
                raise
        
        # Return appropriate wrapper based on function type
        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator
