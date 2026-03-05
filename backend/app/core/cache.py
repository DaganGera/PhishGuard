"""
PhishGuard AI OmniGuard — Redis Cache Wrapper
Async Redis client with get/set/delete/exists operations.
Returns None on miss, never raises on cache failure.
"""

import json
from typing import Any, Optional

import redis.asyncio as aioredis

from app.core.logger import get_logger

logger = get_logger("cache")


class CacheClient:
    """Async Redis cache wrapper with graceful error handling."""

    def __init__(self) -> None:
        self._redis: Optional[aioredis.Redis] = None

    async def connect(self, redis_url: str) -> None:
        """Connect to Redis server."""
        try:
            self._redis = aioredis.from_url(
                redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5,
            )
            await self._redis.ping()
            logger.info("Redis connected", extra={"extra_data": {"url": redis_url}})
        except Exception as e:
            logger.error(
                "Redis connection failed",
                extra={"extra_data": {"error": str(e)}},
            )
            self._redis = None

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()
            logger.info("Redis disconnected")

    async def get(self, key: str) -> Any:
        """
        Get a value from cache.

        Args:
            key: Cache key.

        Returns:
            Cached value or None on miss/error.
        """
        if not self._redis:
            return None
        try:
            value = await self._redis.get(key)
            if value is not None:
                try:
                    return json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    return value
            return None
        except Exception as e:
            logger.warning(
                "Cache get failed",
                extra={"extra_data": {"key": key, "error": str(e)}},
            )
            return None

    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set a value in cache with TTL.

        Args:
            key: Cache key.
            value: Value to cache (will be JSON serialized).
            ttl: Time-to-live in seconds (default 1 hour).

        Returns:
            True if successful, False otherwise.
        """
        if not self._redis:
            return False
        try:
            serialized = json.dumps(value, default=str)
            await self._redis.set(key, serialized, ex=ttl)
            return True
        except Exception as e:
            logger.warning(
                "Cache set failed",
                extra={"extra_data": {"key": key, "error": str(e)}},
            )
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete a key from cache.

        Args:
            key: Cache key to delete.

        Returns:
            True if successful, False otherwise.
        """
        if not self._redis:
            return False
        try:
            await self._redis.delete(key)
            return True
        except Exception as e:
            logger.warning(
                "Cache delete failed",
                extra={"extra_data": {"key": key, "error": str(e)}},
            )
            return False

    async def exists(self, key: str) -> bool:
        """
        Check if a key exists in cache.

        Args:
            key: Cache key to check.

        Returns:
            True if key exists, False otherwise.
        """
        if not self._redis:
            return False
        try:
            return bool(await self._redis.exists(key))
        except Exception as e:
            logger.warning(
                "Cache exists check failed",
                extra={"extra_data": {"key": key, "error": str(e)}},
            )
            return False

    async def ping(self) -> bool:
        """Check Redis connectivity."""
        if not self._redis:
            return False
        try:
            return await self._redis.ping()
        except Exception:
            return False


# Global cache instance
cache = CacheClient()
