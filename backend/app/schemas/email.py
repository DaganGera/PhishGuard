"""
PhishGuard AI OmniGuard — Email Analysis Schemas
Pydantic models for email analysis request/response.
"""

from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.url import URLAnalysisResponse


class EmailAnalysisRequest(BaseModel):
    """Request schema for email analysis."""

    subject: str = Field(..., description="Email subject line", max_length=500)
    body: str = Field(..., description="Email body text", max_length=50000)
    sender_email: Optional[str] = Field(default=None, description="Sender email address")


class EmailAnalysisResponse(BaseModel):
    """Response schema for email analysis."""

    score: float = Field(..., ge=0, le=100, description="Phishing confidence score")
    verdict: str = Field(..., description="PHISHING, SUSPICIOUS, SAFE, or UNKNOWN")
    threat_type: str = Field(default="")
    confidence: float = Field(..., ge=0, le=100)
    ai_generated_probability: Optional[float] = Field(default=None, description="AI-generated content probability")
    is_ai_generated: bool = Field(default=False)
    extracted_urls: list[str] = Field(default_factory=list)
    url_scores: list[URLAnalysisResponse] = Field(default_factory=list)
    top_signals: list[str] = Field(default_factory=list)
    recommendation: str = Field(default="")
    analysis_ms: int = Field(..., description="Total analysis time in milliseconds")
