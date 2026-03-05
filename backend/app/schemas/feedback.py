"""
PhishGuard AI OmniGuard — Feedback Schemas
Pydantic models for user feedback on detections.
"""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    """Request schema for submitting feedback."""

    detection_id: UUID
    user_verdict: str = Field(..., description="correct or incorrect")
    notes: Optional[str] = Field(default=None, max_length=1000)


class FeedbackResponse(BaseModel):
    """Response after feedback submission."""

    id: UUID
    detection_id: UUID
    user_verdict: str
    message: str = "Feedback recorded successfully"

    class Config:
        from_attributes = True
