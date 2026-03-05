"""
PhishGuard AI OmniGuard — URL Analysis Schemas
Pydantic models for URL analysis request/response.
"""

from typing import Optional

from pydantic import BaseModel, Field


class URLAnalysisRequest(BaseModel):
    """Request schema for URL analysis."""

    url: str = Field(..., description="URL to analyze", max_length=2048)


class URLAnalysisResponse(BaseModel):
    """Response schema for URL analysis."""

    url: str
    score: float = Field(..., ge=0, le=100, description="Phishing confidence score 0-100")
    verdict: str = Field(..., description="PHISHING, SUSPICIOUS, SAFE, or UNKNOWN")
    threat_type: str = Field(default="", description="Specific threat classification")
    confidence: float = Field(..., ge=0, le=100)
    top_signals: list[str] = Field(default_factory=list, description="Top risk signals")
    domain_age_days: Optional[int] = Field(default=None, description="Domain age in days via WHOIS")
    virustotal_score: Optional[float] = Field(default=None, description="VirusTotal threat score")
    analysis_ms: int = Field(..., description="Total analysis time in milliseconds")
