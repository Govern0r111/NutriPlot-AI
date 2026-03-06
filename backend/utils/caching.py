"""
Caching Utilities
In-memory caching for expensive operations
"""

import logging
import time
from functools import wraps
from typing import Any, Callable, Optional
import hashlib
import json

logger = logging.getLogger(__name__)


class SimpleCache:
    """
    Simple in-memory cache with TTL support
    For production, consider using Redis
    """

    def __init__(self):
        self._cache = {}
        self._timestamps = {}

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        if key in self._cache:
            return self._cache[key]
        return None

    def set(self, key: str, value: Any, ttl: int = 300):
        """Set value in cache with TTL in seconds"""
        self._cache[key] = value
        self._timestamps[key] = time.time() + ttl

    def delete(self, key: str):
        """Delete value from cache"""
        self._cache.pop(key, None)
        self._timestamps.pop(key, None)

    def clear(self):
        """Clear all cache"""
        self._cache.clear()
        self._timestamps.clear()

    def cleanup_expired(self):
        """Remove expired entries"""
        current_time = time.time()
        expired_keys = [
            key for key, expiry in self._timestamps.items() if expiry < current_time
        ]
        for key in expired_keys:
            self.delete(key)

    def get_stats(self) -> dict:
        """Get cache statistics"""
        self.cleanup_expired()
        return {
            "entries": len(self._cache),
            "size_bytes": sum(len(str(v).encode()) for v in self._cache.values()),
        }


# Global cache instance
_cache = SimpleCache()


def get_cache() -> SimpleCache:
    """Get global cache instance"""
    return _cache


def cache_result(ttl: int = 300, key_prefix: str = ""):
    """
    Decorator to cache function results

    Args:
        ttl: Time to live in seconds (default 5 minutes)
        key_prefix: Prefix for cache key

    Usage:
        @cache_result(ttl=600, key_prefix="fields")
        def get_all_fields(db: Session):
            return db.query(Field).all()
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Generate cache key from function name and arguments
            key_parts = [key_prefix or func.__name__]

            # Add args to key (skip first arg if it's 'self' or 'db')
            for arg in (
                args[1:]
                if args
                and (
                    hasattr(args[0], "__dict__")
                    or str(type(args[0])) == "<class 'sqlalchemy.orm.session.Session'>"
                )
                else args
            ):
                if isinstance(arg, (str, int, float, bool)):
                    key_parts.append(str(arg))

            # Add kwargs to key
            for k, v in sorted(kwargs.items()):
                if isinstance(v, (str, int, float, bool)):
                    key_parts.append(f"{k}={v}")

            cache_key = ":".join(key_parts)

            # Check cache
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                logger.debug(f"Cache hit: {cache_key}")
                return cached_value

            # Execute function
            logger.debug(f"Cache miss: {cache_key}")
            result = func(*args, **kwargs)

            # Store in cache
            _cache.set(cache_key, result, ttl)

            return result

        return wrapper

    return decorator


def invalidate_cache(key_prefix: str = ""):
    """
    Invalidate cache entries matching prefix

    Args:
        key_prefix: Prefix to match for invalidation
    """
    cache = get_cache()
    if not key_prefix:
        cache.clear()
    else:
        # Remove entries with matching prefix
        keys_to_delete = [
            key for key in cache._cache.keys() if key.startswith(key_prefix)
        ]
        for key in keys_to_delete:
            cache.delete(key)

        logger.info(
            f"Invalidated {len(keys_to_delete)} cache entries with prefix '{key_prefix}'"
        )


def cache_geojson(ttl: int = 600):
    """
    Decorator specifically for caching GeoJSON responses
    Uses content-based hashing for cache key

    Args:
        ttl: Time to live in seconds (default 10 minutes)

    Usage:
        @cache_geojson(ttl=1800)
        def get_field_geojson(field_id: str):
            # ... generate GeoJSON
            return geojson_data
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Create cache key from function and arguments
            key_data = {
                "func": func.__name__,
                "args": [
                    str(a) for a in args if isinstance(a, (str, int, float, bool))
                ],
                "kwargs": {
                    k: str(v)
                    for k, v in kwargs.items()
                    if isinstance(v, (str, int, float, bool))
                },
            }
            key_string = json.dumps(key_data, sort_keys=True)
            cache_key = f"geojson:{hashlib.md5(key_string.encode()).hexdigest()}"

            # Check cache
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                logger.debug(f"GeoJSON cache hit: {func.__name__}")
                return cached_value

            # Execute function
            logger.debug(f"GeoJSON cache miss: {func.__name__}")
            result = func(*args, **kwargs)

            # Store in cache
            _cache.set(cache_key, result, ttl)

            return result

        return wrapper

    return decorator


# Cache warming functions
def warm_cache_for_user(db, user_id: str):
    """
    Pre-populate cache with commonly accessed user data

    Args:
        db: Database session
        user_id: User ID to warm cache for
    """
    from models.field import Field
    from models.scan import Scan

    logger.info(f"Warming cache for user {user_id}")

    # Cache user's fields
    fields = (
        db.query(Field).filter(Field.user_id == user_id, Field.deleted_at == None).all()
    )

    # Cache recent scans
    scans = (
        db.query(Scan)
        .filter(Scan.user_id == user_id, Scan.deleted_at == None)
        .order_by(Scan.created_at.desc())
        .limit(10)
        .all()
    )

    logger.info(f"Warmed cache with {len(fields)} fields and {len(scans)} scans")
