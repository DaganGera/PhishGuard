"""
PhishGuard AI OmniGuard — FastAPI Application Entry Point
Creates the FastAPI app with CORS, router registration, and lifecycle events.
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1 import analyze, crawl, dashboard, feedback, health, qr, simulate, voice
from app.config import settings
from app.core.cache import cache
from app.core.exceptions import PhishGuardError
from app.core.logger import get_logger
from app.core.rate_limiter import limiter
from app.db.session import close_db, init_db

logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan — startup and shutdown events."""

    # === STARTUP ===
    logger.info("PhishGuard AI OmniGuard starting...")

    # Connect to Redis
    await cache.connect(settings.REDIS_URL)

    # Initialize database tables (dev only — use Alembic in production)
    if settings.is_development:
        await init_db()

    # Initialize model status tracking
    app.state.models_loaded = {
        "url_classifier": False,
        "text_classifier": False,
        "vishing_classifier": False,
        "ai_detector": False,
    }

    # Load ML models
    import os
    import joblib

    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")

    # URL Classifier
    url_model_path = os.path.join(models_dir, "url_classifier_v1.pkl")
    if os.path.exists(url_model_path):
        try:
            app.state.url_model = joblib.load(url_model_path)
            app.state.models_loaded["url_classifier"] = True
            logger.info("URL classifier model loaded")
        except Exception as e:
            logger.error(f"Failed to load URL classifier: {e}")

    # Text Classifier
    text_model_path = os.path.join(models_dir, "text_classifier_v1.pkl")
    if os.path.exists(text_model_path):
        try:
            app.state.text_model = joblib.load(text_model_path)
            app.state.models_loaded["text_classifier"] = True
            logger.info("Text classifier model loaded")
        except Exception as e:
            logger.error(f"Failed to load text classifier: {e}")

    # AI Detector SVM
    ai_model_path = os.path.join(models_dir, "ai_detector_svm_v1.pkl")
    if os.path.exists(ai_model_path):
        try:
            app.state.ai_detector_model = joblib.load(ai_model_path)
            app.state.models_loaded["ai_detector"] = True
            logger.info("AI detector model loaded")
        except Exception as e:
            logger.error(f"Failed to load AI detector: {e}")

    # Vishing classifier (pattern-based, always available)
    app.state.models_loaded["vishing_classifier"] = True
    logger.info("Vishing classifier ready (pattern-based)")

    # Initialize WebSocket connection manager
    app.state.ws_connections: set = set()

    logger.info(
        "PhishGuard started",
        extra={
            "extra_data": {
                "environment": settings.ENVIRONMENT,
                "db_connected": True,
                "models": app.state.models_loaded,
            }
        },
    )

    yield

    # === SHUTDOWN ===
    logger.info("PhishGuard shutting down...")
    await cache.disconnect()
    await close_db()
    logger.info("PhishGuard stopped")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title="PhishGuard AI OmniGuard",
        description="AI-Powered Multi-Channel Cyber Threat Detection Platform",
        version="2.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # --- Middleware ---

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Rate limiting
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # --- Exception Handlers ---

    @app.exception_handler(PhishGuardError)
    async def phishguard_error_handler(
        request: Request, exc: PhishGuardError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict(),
        )

    @app.exception_handler(Exception)
    async def general_error_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error(
            "Unhandled exception",
            extra={"extra_data": {"error": str(exc), "path": str(request.url)}},
            exc_info=exc,
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "code": "INTERNAL_ERROR",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    # --- Routers ---
    app.include_router(health.router, prefix=settings.API_V1_PREFIX, tags=["Health"])
    app.include_router(analyze.router, prefix=settings.API_V1_PREFIX, tags=["Analysis"])
    app.include_router(crawl.router, prefix=settings.API_V1_PREFIX, tags=["Crawler"])
    app.include_router(voice.router, prefix=settings.API_V1_PREFIX, tags=["Voice"])
    app.include_router(qr.router, prefix=settings.API_V1_PREFIX, tags=["QR Code"])
    app.include_router(feedback.router, prefix=settings.API_V1_PREFIX, tags=["Feedback"])
    app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX, tags=["Dashboard"])
    app.include_router(simulate.router, prefix=settings.API_V1_PREFIX, tags=["Simulator"])

    return app


# Create the app instance
app = create_app()
