"""
PhishGuard AI OmniGuard — Deep Crawl Endpoint
POST /crawl/site — triggers deep web crawler agent.
"""

import asyncio
import time
from dataclasses import asdict
from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.logger import get_logger
from app.core.rate_limiter import limiter
from app.core.security import hash_input, is_public_url, validate_url
from app.db.crud import log_detection, save_crawl_report
from app.dependencies import get_db
from app.schemas.crawl import (
    CrawlReportResponse,
    CrawlRequest,
    FormThreats,
    JSThreats,
    NetworkThreats,
    RedirectChain,
)

logger = get_logger("api.crawl")
router = APIRouter()


@router.post("/crawl/site", response_model=CrawlReportResponse)
@limiter.limit(settings.CRAWL_RATE_LIMIT)
async def crawl_site(
    request: Request,
    body: CrawlRequest,
    db: AsyncSession = Depends(get_db),
) -> CrawlReportResponse:
    """
    Deep crawl a website for threats.
    Analyzes JavaScript, forms, network requests, and visual similarity.
    Rate limited: 2 req/min per IP.
    """
    start_time = time.time()
    url = body.url

    if not validate_url(url):
        return CrawlReportResponse(
            url=url,
            threat_score=0,
            threats_found=["Invalid URL"],
            crawl_duration_ms=0,
        )

    if not await asyncio.to_thread(is_public_url, url):
        return CrawlReportResponse(
            url=url,
            threat_score=0,
            threats_found=["URL points to a private or unresolvable address, not crawled"],
            crawl_duration_ms=int((time.time() - start_time) * 1000),
        )

    # Run URL classifier first — skip crawl if score < 30
    from app.ml.url_classifier import URLClassifier
    classifier = URLClassifier.load(settings.URL_MODEL_PATH)
    url_prediction = classifier.predict(url)

    if url_prediction.score < 30:
        crawl_ms = int((time.time() - start_time) * 1000)
        return CrawlReportResponse(
            url=url,
            threat_score=url_prediction.score,
            threats_found=["URL classified as low-risk, deep crawl skipped"],
            crawl_duration_ms=crawl_ms,
        )

    # Attempt deep crawl
    js_threats = JSThreats()
    form_threats = FormThreats()
    network_threats = NetworkThreats()
    redirect_chain = RedirectChain()
    threats_found: list[str] = []
    threat_score = url_prediction.score

    try:
        from app.crawler.agent import CrawlerAgent
        agent = CrawlerAgent()
        report = asdict(await agent.crawl(url, timeout_s=10))

        js_threats = JSThreats(**report.get("js_threats", {})) if report.get("js_threats") else JSThreats()
        form_threats = FormThreats(**report.get("form_threats", {})) if report.get("form_threats") else FormThreats()
        network_threats = NetworkThreats(**report.get("network_threats", {})) if report.get("network_threats") else NetworkThreats()
        redirect_chain = RedirectChain(**report.get("redirect_chain", {})) if report.get("redirect_chain") else RedirectChain()
        threats_found = report.get("threats_found", [])
        threat_score = report.get("threat_score", threat_score)

    except ImportError:
        logger.info("Crawler agent not yet implemented, using URL classifier only")
        threats_found.append("Deep crawler module pending implementation")
    except Exception as e:
        logger.error("Crawl failed", extra={"extra_data": {"error": str(e)}})
        threats_found.append(f"Crawl error: {str(e)[:100]}")

    crawl_ms = int((time.time() - start_time) * 1000)

    # Save report to DB
    await save_crawl_report(db, url, {
        "threat_score": threat_score,
        "js_threats": js_threats.model_dump(),
        "form_threats": form_threats.model_dump(),
        "network_threats": network_threats.model_dump(),
        "redirect_chain": redirect_chain.model_dump(),
        "threats_found": threats_found,
        "crawl_duration_ms": crawl_ms,
    })

    # Log detection
    verdict = "PHISHING" if threat_score >= 70 else (
        "SUSPICIOUS" if threat_score >= 40 else "SAFE"
    )
    await log_detection(
        db=db,
        channel="web",
        threat_type="Deep Crawl",
        confidence=threat_score,
        verdict=verdict,
        input_hash=hash_input(url),
        metadata={"url_preview": url[:100], "threats": threats_found[:5]},
        source_ip=request.client.host if request.client else None,
    )

    # Broadcast
    try:
        from app.api.v1.dashboard import broadcast_detection
        await broadcast_detection({
            "channel": "web",
            "threat_type": "Deep Crawl",
            "confidence": threat_score,
            "verdict": verdict,
            "input_preview": url[:80],
            "top_signals": threats_found[:3],
        })
    except Exception:
        pass

    return CrawlReportResponse(
        url=url,
        threat_score=threat_score,
        js_threats=js_threats,
        form_threats=form_threats,
        network_threats=network_threats,
        redirect_chain=redirect_chain,
        threats_found=threats_found,
        crawl_duration_ms=crawl_ms,
    )
