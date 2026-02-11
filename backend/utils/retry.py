"""
Retry Logic for External API Calls
Implements exponential backoff for resilient external service calls
"""
import time
import logging
from functools import wraps
from typing import Optional, Callable, Type, Tuple
from utils.exceptions import ExternalServiceError

logger = logging.getLogger(__name__)


def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable] = None
):
    """
    Retry decorator with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts (default: 3)
        initial_delay: Initial delay in seconds (default: 1.0)
        backoff_factor: Multiplier for delay after each attempt (default: 2.0)
        max_delay: Maximum delay between retries in seconds (default: 30.0)
        exceptions: Tuple of exception types to retry on (default: all Exception)
        on_retry: Optional callback function called on each retry
        
    Usage:
        @retry_with_backoff(max_attempts=3, initial_delay=1.0)
        def call_external_api():
            response = requests.get('https://api.example.com/data')
            return response.json()
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    # Attempt the function call
                    result = func(*args, **kwargs)
                    
                    # Success! Log if this wasn't the first attempt
                    if attempt > 1:
                        logger.info(
                            f"✓ {func.__name__} succeeded on attempt {attempt}/{max_attempts}"
                        )
                    
                    return result
                    
                except exceptions as e:
                    last_exception = e
                    
                    # If this was the last attempt, raise the exception
                    if attempt == max_attempts:
                        logger.error(
                            f"✗ {func.__name__} failed after {max_attempts} attempts: {str(e)}"
                        )
                        break
                    
                    # Log the retry
                    logger.warning(
                        f"⟳ {func.__name__} failed (attempt {attempt}/{max_attempts}): {str(e)}. "
                        f"Retrying in {delay:.1f}s..."
                    )
                    
                    # Call the on_retry callback if provided
                    if on_retry:
                        try:
                            on_retry(attempt, delay, e)
                        except Exception as callback_error:
                            logger.error(f"Retry callback error: {callback_error}")
                    
                    # Wait before retrying
                    time.sleep(delay)
                    
                    # Calculate next delay with exponential backoff
                    delay = min(delay * backoff_factor, max_delay)
            
            # All attempts failed, raise the last exception
            raise last_exception
        
        return wrapper
    return decorator


def retry_async_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    max_delay: float = 30.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable] = None
):
    """
    Async version of retry decorator with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts (default: 3)
        initial_delay: Initial delay in seconds (default: 1.0)
        backoff_factor: Multiplier for delay after each attempt (default: 2.0)
        max_delay: Maximum delay between retries in seconds (default: 30.0)
        exceptions: Tuple of exception types to retry on (default: all Exception)
        on_retry: Optional async callback function called on each retry
        
    Usage:
        @retry_async_with_backoff(max_attempts=3)
        async def call_external_api():
            async with httpx.AsyncClient() as client:
                response = await client.get('https://api.example.com/data')
                return response.json()
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            import asyncio
            
            delay = initial_delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    # Attempt the async function call
                    result = await func(*args, **kwargs)
                    
                    # Success! Log if this wasn't the first attempt
                    if attempt > 1:
                        logger.info(
                            f"✓ {func.__name__} succeeded on attempt {attempt}/{max_attempts}"
                        )
                    
                    return result
                    
                except exceptions as e:
                    last_exception = e
                    
                    # If this was the last attempt, raise the exception
                    if attempt == max_attempts:
                        logger.error(
                            f"✗ {func.__name__} failed after {max_attempts} attempts: {str(e)}"
                        )
                        break
                    
                    # Log the retry
                    logger.warning(
                        f"⟳ {func.__name__} failed (attempt {attempt}/{max_attempts}): {str(e)}. "
                        f"Retrying in {delay:.1f}s..."
                    )
                    
                    # Call the on_retry callback if provided
                    if on_retry:
                        try:
                            await on_retry(attempt, delay, e)
                        except Exception as callback_error:
                            logger.error(f"Retry callback error: {callback_error}")
                    
                    # Wait before retrying
                    await asyncio.sleep(delay)
                    
                    # Calculate next delay with exponential backoff
                    delay = min(delay * backoff_factor, max_delay)
            
            # All attempts failed, raise the last exception
            raise last_exception
        
        return wrapper
    return decorator


# Predefined retry configurations for common scenarios

def retry_external_api(func):
    """
    Retry decorator for external API calls
    - 3 attempts
    - 1 second initial delay
    - 2x backoff factor
    - Retries on any Exception
    """
    return retry_with_backoff(
        max_attempts=3,
        initial_delay=1.0,
        backoff_factor=2.0,
        exceptions=(Exception,)
    )(func)


def retry_database(func):
    """
    Retry decorator for database operations
    - 3 attempts
    - 0.5 second initial delay
    - 2x backoff factor
    - Max 5 second delay
    """
    return retry_with_backoff(
        max_attempts=3,
        initial_delay=0.5,
        backoff_factor=2.0,
        max_delay=5.0,
        exceptions=(Exception,)
    )(func)


def retry_storage_upload(func):
    """
    Retry decorator for storage uploads (Supabase)
    - 5 attempts (uploads can be flaky)
    - 2 second initial delay
    - 2x backoff factor
    - Max 30 second delay
    """
    return retry_with_backoff(
        max_attempts=5,
        initial_delay=2.0,
        backoff_factor=2.0,
        max_delay=30.0,
        exceptions=(Exception,)
    )(func)


def retry_ml_inference(func):
    """
    Retry decorator for ML model inference
    - 2 attempts (ML is usually reliable)
    - 0.5 second initial delay
    - 2x backoff factor
    """
    return retry_with_backoff(
        max_attempts=2,
        initial_delay=0.5,
        backoff_factor=2.0,
        exceptions=(Exception,)
    )(func)


# Context manager for retrying code blocks

class RetryContext:
    """
    Context manager for retrying code blocks
    
    Usage:
        with RetryContext(max_attempts=3) as retry:
            response = requests.get('https://api.example.com')
            data = response.json()
    """
    
    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 1.0,
        backoff_factor: float = 2.0,
        max_delay: float = 30.0,
        exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.backoff_factor = backoff_factor
        self.max_delay = max_delay
        self.exceptions = exceptions
        self.current_attempt = 0
        self.delay = initial_delay
    
    def __enter__(self):
        self.current_attempt = 1
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            # No exception, success
            return True
        
        if not issubclass(exc_type, self.exceptions):
            # Exception not in retry list, don't retry
            return False
        
        if self.current_attempt >= self.max_attempts:
            # Max attempts reached, raise the exception
            logger.error(
                f"✗ Code block failed after {self.max_attempts} attempts: {exc_val}"
            )
            return False
        
        # Log retry
        logger.warning(
            f"⟳ Code block failed (attempt {self.current_attempt}/{self.max_attempts}): {exc_val}. "
            f"Retrying in {self.delay:.1f}s..."
        )
        
        # Wait before retrying
        time.sleep(self.delay)
        
        # Update for next attempt
        self.current_attempt += 1
        self.delay = min(self.delay * self.backoff_factor, self.max_delay)
        
        # Suppress the exception to retry
        return True
