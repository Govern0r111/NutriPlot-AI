"""
Sentry integration for error tracking and performance monitoring

Captures exceptions, tracks performance, and provides error context.

Phase 16.2: Monitoring integration
"""
import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.fastapi import FastApiIntegration
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


def init_sentry():
    """
    Initialize Sentry error tracking and performance monitoring.
    
    Only initializes if SENTRY_DSN is configured and ENABLE_SENTRY is True.
    """
    if not settings.ENABLE_SENTRY or not settings.SENTRY_DSN:
        logger.info("Sentry disabled or DSN not configured")
        return
    
    try:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.SENTRY_ENVIRONMENT,
            
            # Integrations
            integrations=[
                FastApiIntegration(),
                SqlalchemyIntegration(),
                LoggingIntegration(
                    level=None,  # Capture all levels
                    event_level=None  # Don't send logs as breadcrumbs
                ),
            ],
            
            # Performance Monitoring
            traces_sample_rate=settings.SENTRY_TRACES_SAMPLE_RATE,
            
            # Release tracking
            release=f"nutriplot-backend@{settings.MODEL_VERSION}",
            
            # Error filtering
            before_send=before_send_filter,
            
            # Additional options
            attach_stacktrace=True,
            send_default_pii=False,  # Don't send personally identifiable info
        )
        
        logger.info(
            f"Sentry initialized: environment={settings.SENTRY_ENVIRONMENT}, "
            f"traces_sample_rate={settings.SENTRY_TRACES_SAMPLE_RATE}"
        )
    
    except Exception as e:
        logger.error(f"Failed to initialize Sentry: {e}", exc_info=True)


def before_send_filter(event, hint):
    """
    Filter events before sending to Sentry.
    
    Allows filtering out certain errors or adding custom context.
    
    Args:
        event: Sentry event dictionary
        hint: Additional event context
        
    Returns:
        Modified event or None to drop the event
    """
    # Don't send validation errors (400-level errors) to Sentry
    if "exc_info" in hint:
        exc_type, exc_value, tb = hint["exc_info"]
        
        # Filter out common HTTP errors that aren't bugs
        if exc_type.__name__ in ["ValidationError", "HTTPException"]:
            # Only send 500-level errors
            if hasattr(exc_value, "status_code") and exc_value.status_code < 500:
                return None
    
    # Add custom tags
    event.setdefault("tags", {})
    event["tags"]["app_version"] = settings.MODEL_VERSION
    
    return event


def capture_exception(exception: Exception, **context):
    """
    Manually capture an exception and send to Sentry.
    
    Args:
        exception: Exception to capture
        **context: Additional context (user_id, request_id, etc.)
        
    Example:
        try:
            risky_operation()
        except Exception as e:
            capture_exception(e, user_id="user-123", operation="process_scan")
            raise
    """
    if not settings.ENABLE_SENTRY:
        return
    
    with sentry_sdk.push_scope() as scope:
        # Add context
        for key, value in context.items():
            scope.set_context(key, {"value": str(value)})
        
        # Capture exception
        sentry_sdk.capture_exception(exception)


def capture_message(message: str, level: str = "info", **context):
    """
    Manually capture a message and send to Sentry.
    
    Args:
        message: Message to capture
        level: Severity level (debug, info, warning, error, fatal)
        **context: Additional context
        
    Example:
        capture_message("ML model confidence low", level="warning", confidence=0.3)
    """
    if not settings.ENABLE_SENTRY:
        return
    
    with sentry_sdk.push_scope() as scope:
        # Add context
        for key, value in context.items():
            scope.set_context(key, {"value": str(value)})
        
        # Capture message
        sentry_sdk.capture_message(message, level=level)


def set_user_context(user_id: str, email: str = None):
    """
    Set user context for Sentry events.
    
    Should be called after authentication to associate errors with users.
    
    Args:
        user_id: User ID
        email: User email (optional, but helpful for support)
    """
    if not settings.ENABLE_SENTRY:
        return
    
    sentry_sdk.set_user({
        "id": user_id,
        "email": email
    })


def clear_user_context():
    """Clear user context (e.g., on logout)"""
    if not settings.ENABLE_SENTRY:
        return
    
    sentry_sdk.set_user(None)


def add_breadcrumb(message: str, category: str = "default", level: str = "info", **data):
    """
    Add a breadcrumb to track events leading up to an error.
    
    Breadcrumbs help understand the sequence of events before an error.
    
    Args:
        message: Breadcrumb message
        category: Category (auth, database, http, etc.)
        level: Severity level
        **data: Additional data
        
    Example:
        add_breadcrumb("User logged in", category="auth", user_id="123")
        add_breadcrumb("Uploading image", category="storage", file_size_mb=2.3)
    """
    if not settings.ENABLE_SENTRY:
        return
    
    sentry_sdk.add_breadcrumb(
        message=message,
        category=category,
        level=level,
        data=data
    )
