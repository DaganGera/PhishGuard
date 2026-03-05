"""
PhishGuard AI OmniGuard — SQLAlchemy ORM Models
Detection, FeedbackLog, CrawlReport, DomainCache tables.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


class Detection(Base):
    """Records every threat detection across all channels."""

    __tablename__ = "detections"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel = Column(String(50), nullable=False, index=True)  # url, email, voice, whatsapp, qr, sms
    threat_type = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    verdict = Column(String(20), nullable=False, index=True)  # PHISHING, SUSPICIOUS, SAFE, UNKNOWN
    input_hash = Column(String(64), nullable=False, index=True)
    metadata_ = Column("metadata", JSON, nullable=True)
    source_ip = Column(String(45), nullable=True)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    # Relationships
    feedback = relationship("FeedbackLog", back_populates="detection", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Detection {self.channel}:{self.verdict} conf={self.confidence}>"


class FeedbackLog(Base):
    """Logs user feedback on detections for retraining."""

    __tablename__ = "feedback_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    detection_id = Column(
        UUID(as_uuid=True),
        ForeignKey("detections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_verdict = Column(String(20), nullable=False)  # correct, incorrect
    notes = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    detection = relationship("Detection", back_populates="feedback")

    def __repr__(self) -> str:
        return f"<FeedbackLog detection={self.detection_id} verdict={self.user_verdict}>"


class CrawlReport(Base):
    """Stores deep web crawler analysis results."""

    __tablename__ = "crawl_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(String(2048), nullable=False, index=True)
    threat_score = Column(Float, nullable=False, default=0.0)
    js_threats = Column(JSON, nullable=True)
    form_threats = Column(JSON, nullable=True)
    network_threats = Column(JSON, nullable=True)
    redirect_chain = Column(JSON, nullable=True)
    visual_match = Column(JSON, nullable=True)
    screenshot_path = Column(String(500), nullable=True)
    threats_found = Column(JSON, nullable=True)
    crawl_duration_ms = Column(Integer, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:
        return f"<CrawlReport url={self.url[:50]} score={self.threat_score}>"


class DomainCache(Base):
    """Caches domain reputation data from external APIs."""

    __tablename__ = "domain_cache"

    domain = Column(String(255), primary_key=True)
    virustotal_score = Column(Float, nullable=True)
    abuseipdb_score = Column(Float, nullable=True)
    age_days = Column(Integer, nullable=True)
    registrar = Column(String(255), nullable=True)
    cached_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<DomainCache {self.domain} vt={self.virustotal_score}>"
