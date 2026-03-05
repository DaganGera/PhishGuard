"""
PhishGuard AI OmniGuard — QR Analysis Schemas
Pydantic models for QR code decoding and analysis.
"""

from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.url import URLAnalysisResponse


class QRAnalysisResponse(BaseModel):
    """Response schema for QR code analysis."""

    decoded_content: str = Field(..., description="Decoded QR code content")
    content_type: str = Field(..., description="url, phone, or text")
    url_analysis: Optional[URLAnalysisResponse] = None
    threat_score: float = Field(default=0.0, ge=0, le=100)
    verdict: str = Field(default="UNKNOWN")
    recommendation: str = Field(default="")
