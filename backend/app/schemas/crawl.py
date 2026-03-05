"""
PhishGuard AI OmniGuard — Crawl Schemas
Pydantic models for the deep web crawler.
"""

from typing import Optional

from pydantic import BaseModel, Field


class CrawlRequest(BaseModel):
    """Request schema for site crawling."""

    url: str = Field(..., description="URL to crawl", max_length=2048)


class JSThreats(BaseModel):
    """JavaScript threat analysis results."""

    eval_obfuscation: bool = False
    crypto_miner: bool = False
    keylogger_detected: bool = False
    suspicious_scripts: list[str] = Field(default_factory=list)


class FormThreats(BaseModel):
    """Form threat analysis results."""

    credential_harvesting: bool = False
    suspicious_forms: list[dict] = Field(default_factory=list)


class NetworkThreats(BaseModel):
    """Network threat analysis results."""

    external_domains: list[str] = Field(default_factory=list)
    suspicious_xhr: list[str] = Field(default_factory=list)
    data_exfil_signals: list[str] = Field(default_factory=list)


class RedirectChain(BaseModel):
    """Redirect chain analysis."""

    hops: list[dict] = Field(default_factory=list)
    is_suspicious: bool = False
    reason: str = ""


class VisualMatch(BaseModel):
    """Visual similarity check result."""

    matched_brand: Optional[str] = None
    similarity_score: float = 0.0
    is_suspicious: bool = False


class CrawlReportResponse(BaseModel):
    """Response schema for crawl report."""

    url: str
    threat_score: float = Field(..., ge=0, le=100)
    js_threats: JSThreats = Field(default_factory=JSThreats)
    form_threats: FormThreats = Field(default_factory=FormThreats)
    network_threats: NetworkThreats = Field(default_factory=NetworkThreats)
    redirect_chain: RedirectChain = Field(default_factory=RedirectChain)
    visual_match: Optional[VisualMatch] = None
    screenshot_url: Optional[str] = None
    threats_found: list[str] = Field(default_factory=list)
    crawl_duration_ms: int = Field(default=0)
