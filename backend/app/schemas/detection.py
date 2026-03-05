"""
PhishGuard AI OmniGuard — Detection Schemas
Pydantic models for the unified detection event.
"""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class DetectionEvent(BaseModel):
    """Unified detection event schema logged to DB for every detection."""

    id: UUID
    channel: str = Field(..., description="Detection channel: url, email, voice, whatsapp, qr, sms")
    threat_type: str = Field(..., description="Type of threat detected")
    confidence: float = Field(..., ge=0, le=100, description="Confidence score 0-100")
    verdict: str = Field(..., description="PHISHING, SUSPICIOUS, SAFE, or UNKNOWN")
    input_hash: str = Field(..., description="SHA-256 hash of the analyzed input")
    metadata: Optional[dict[str, Any]] = Field(default=None, description="Additional detection metadata")
    source_ip: Optional[str] = None
    is_resolved: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class DetectionListResponse(BaseModel):
    """Response for listing detections."""

    detections: list[DetectionEvent]
    total: int


class FeedbackRequest(BaseModel):
    """Request schema for submitting feedback on a detection."""

    detection_id: UUID
    user_verdict: str = Field(..., description="correct or incorrect")
    notes: Optional[str] = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    """Response after submitting feedback."""

    id: UUID
    detection_id: UUID
    user_verdict: str
    created_at: datetime

    class Config:
        from_attributes = True
