"""
PhishGuard AI OmniGuard — Health Check Endpoint
GET /api/v1/health — checks DB, Redis, and models loaded status.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cache import CacheClient
from app.core.logger import get_logger
from app.dependencies import get_db, get_redis

logger = get_logger("api.health")
router = APIRouter()


@router.get("/health")
async def health_check(
    request: Request,
    db: AsyncSession = Depends(get_db),
    redis: CacheClient = Depends(get_redis),
) -> dict:
    """
    Health check endpoint.
    Verifies database, Redis, and ML model status.
    """
    # Check DB
    db_ok = False
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception as e:
        logger.warning("DB health check failed", extra={"extra_data": {"error": str(e)}})

    # Check Redis
    redis_ok = await redis.ping()

    # Check models from app state
    models_loaded = getattr(request.app.state, "models_loaded", {
        "url_classifier": False,
        "text_classifier": False,
        "vishing_classifier": False,
        "ai_detector": False,
    })

    status = "ok" if (db_ok and redis_ok) else "degraded"

    return {
        "status": status,
        "db": db_ok,
        "redis": redis_ok,
        "models_loaded": models_loaded,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
