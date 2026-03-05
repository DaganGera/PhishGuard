"""
PhishGuard AI OmniGuard — Voice Analysis Schemas
Pydantic models for voice/vishing analysis.
"""

from typing import Optional

from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    """A segment of the transcript with timing."""

    start: float
    end: float
    text: str


class VishingTactic(BaseModel):
    """A detected vishing tactic."""

    text: str
    tactic: str
    confidence: float


class VoiceAnalysisResponse(BaseModel):
    """Response schema for voice/vishing analysis."""

    score: float = Field(..., ge=0, le=100, description="Vishing confidence score")
    verdict: str = Field(..., description="VISHING, SUSPICIOUS, or SAFE")
    transcript: str = Field(default="")
    language: str = Field(default="en")
    segments: list[TranscriptSegment] = Field(default_factory=list)
    tactics_detected: list[str] = Field(default_factory=list)
    impersonated_entity: Optional[str] = None
    highlighted_segments: list[VishingTactic] = Field(default_factory=list)
    recommendation: str = Field(default="")
    analysis_ms: int = Field(..., description="Total analysis time in milliseconds")
