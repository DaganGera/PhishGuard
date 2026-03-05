"""
PhishGuard AI OmniGuard — Application Configuration
All settings read from environment variables via pydantic-settings.
"""

from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/phishguard"

    # Cache
    REDIS_URL: str = "redis://localhost:6379"

    # Object Storage
    MINIO_URL: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"

    # External APIs
    VIRUSTOTAL_API_KEY: str = ""
    GPTZERO_API_KEY: str = ""
    ABUSEIPDB_API_KEY: str = ""
    WHATSAPP_TOKEN: str = ""
    WHATSAPP_VERIFY_TOKEN: str = ""

    # App
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # API
    API_V1_PREFIX: str = "/api/v1"
    RATE_LIMIT: str = "10/minute"
    CRAWL_RATE_LIMIT: str = "2/minute"

    # ML Models
    URL_MODEL_PATH: str = "models/url_classifier_v1.pkl"
    TEXT_MODEL_PATH: str = "models/text_classifier_v1.pkl"
    DISTILBERT_MODEL_PATH: str = "models/distilbert_phishing"
    VISHING_MODEL_PATH: str = "models/vishing_classifier_v1"
    AI_DETECTOR_MODEL_PATH: str = "models/ai_detector_svm_v1.pkl"
    BRAND_HASHES_PATH: str = "models/brand_hashes.json"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"


settings = Settings()
