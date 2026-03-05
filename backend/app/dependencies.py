"""
PhishGuard AI OmniGuard — FastAPI Dependencies
Injected into every route via Depends().
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, settings
from app.core.cache import CacheClient, cache
from app.db.session import AsyncSessionLocal


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yields an async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_redis() -> CacheClient:
    """Returns the global Redis cache client."""
    return cache


def get_settings() -> Settings:
    """Returns the application settings."""
    return settings
