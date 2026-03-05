"""
PhishGuard AI OmniGuard — CRUD Operations
All database operations go through this module. No raw SQL anywhere else.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import get_logger
from app.db.models import CrawlReport, Detection, DomainCache, FeedbackLog

logger = get_logger("db.crud")


async def log_detection(
    db: AsyncSession,
    channel: str,
    threat_type: str,
    confidence: float,
    verdict: str,
    input_hash: str,
    metadata: Optional[dict[str, Any]] = None,
    source_ip: Optional[str] = None,
) -> Detection:
    """
    Log a new detection event to the database.

    Args:
        db: Async database session.
        channel: Detection channel (url, email, voice, whatsapp, qr, sms).
        threat_type: Type of threat detected.
        confidence: Confidence score (0-100).
        verdict: Verdict (PHISHING, SUSPICIOUS, SAFE, UNKNOWN).
        input_hash: SHA-256 hash of the input data.
        metadata: Additional detection metadata.
        source_ip: Source IP of the request.

    Returns:
        Created Detection record.
    """
    detection = Detection(
        id=uuid.uuid4(),
        channel=channel,
        threat_type=threat_type,
        confidence=confidence,
        verdict=verdict,
        input_hash=input_hash,
        metadata_=metadata or {},
        source_ip=source_ip,
    )
    db.add(detection)
    await db.commit()
    await db.refresh(detection)
    logger.info(
        "Detection logged",
        extra={
            "extra_data": {
                "detection_id": str(detection.id),
                "channel": channel,
                "verdict": verdict,
                "confidence": confidence,
            }
        },
    )
    return detection


async def get_recent_detections(
    db: AsyncSession,
    limit: int = 50,
    channel: Optional[str] = None,
    verdict: Optional[str] = None,
) -> list[Detection]:
    """
    Get recent detections, optionally filtered by channel or verdict.

    Args:
        db: Async database session.
        limit: Maximum number of results.
        channel: Optional channel filter.
        verdict: Optional verdict filter.

    Returns:
        List of Detection records.
    """
    query = select(Detection).order_by(Detection.created_at.desc()).limit(limit)

    if channel:
        query = query.where(Detection.channel == channel)
    if verdict:
        query = query.where(Detection.verdict == verdict)

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_detection_by_id(
    db: AsyncSession, detection_id: uuid.UUID
) -> Optional[Detection]:
    """Get a single detection by ID."""
    result = await db.execute(
        select(Detection).where(Detection.id == detection_id)
    )
    return result.scalar_one_or_none()


async def log_feedback(
    db: AsyncSession,
    detection_id: uuid.UUID,
    user_verdict: str,
    notes: Optional[str] = None,
) -> FeedbackLog:
    """
    Log user feedback on a detection.

    Args:
        db: Async database session.
        detection_id: ID of the detection being reviewed.
        user_verdict: User's verdict (correct, incorrect).
        notes: Optional notes.

    Returns:
        Created FeedbackLog record.
    """
    feedback = FeedbackLog(
        id=uuid.uuid4(),
        detection_id=detection_id,
        user_verdict=user_verdict,
        notes=notes,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    logger.info(
        "Feedback logged",
        extra={
            "extra_data": {
                "detection_id": str(detection_id),
                "user_verdict": user_verdict,
            }
        },
    )
    return feedback


async def save_crawl_report(
    db: AsyncSession,
    url: str,
    report_data: dict[str, Any],
) -> CrawlReport:
    """
    Save a deep web crawler report.

    Args:
        db: Async database session.
        url: Crawled URL.
        report_data: Full crawler report data.

    Returns:
        Created CrawlReport record.
    """
    report = CrawlReport(
        id=uuid.uuid4(),
        url=url,
        threat_score=report_data.get("threat_score", 0.0),
        js_threats=report_data.get("js_threats"),
        form_threats=report_data.get("form_threats"),
        network_threats=report_data.get("network_threats"),
        redirect_chain=report_data.get("redirect_chain"),
        visual_match=report_data.get("visual_match"),
        screenshot_path=report_data.get("screenshot_path"),
        threats_found=report_data.get("threats_found"),
        crawl_duration_ms=report_data.get("crawl_duration_ms"),
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report


async def get_domain_cache(
    db: AsyncSession, domain: str
) -> Optional[DomainCache]:
    """
    Get cached domain reputation data.

    Args:
        db: Async database session.
        domain: Domain name.

    Returns:
        DomainCache record or None if not cached.
    """
    result = await db.execute(
        select(DomainCache).where(DomainCache.domain == domain)
    )
    cached = result.scalar_one_or_none()

    # Check if cache is stale (older than 24 hours)
    if cached and cached.cached_at:
        age = datetime.now(timezone.utc) - cached.cached_at.replace(tzinfo=timezone.utc)
        if age > timedelta(hours=24):
            return None

    return cached


async def upsert_domain_cache(
    db: AsyncSession,
    domain: str,
    vt_score: Optional[float] = None,
    age_days: Optional[int] = None,
    abuseipdb_score: Optional[float] = None,
    registrar: Optional[str] = None,
) -> DomainCache:
    """
    Insert or update domain cache entry.

    Args:
        db: Async database session.
        domain: Domain name.
        vt_score: VirusTotal score.
        age_days: Domain age in days.
        abuseipdb_score: AbuseIPDB score.
        registrar: Domain registrar.

    Returns:
        DomainCache record.
    """
    stmt = insert(DomainCache).values(
        domain=domain,
        virustotal_score=vt_score,
        age_days=age_days,
        abuseipdb_score=abuseipdb_score,
        registrar=registrar,
        cached_at=datetime.now(timezone.utc),
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=["domain"],
        set_={
            "virustotal_score": vt_score,
            "age_days": age_days,
            "abuseipdb_score": abuseipdb_score,
            "registrar": registrar,
            "cached_at": datetime.now(timezone.utc),
        },
    )
    await db.execute(stmt)
    await db.commit()

    result = await db.execute(
        select(DomainCache).where(DomainCache.domain == domain)
    )
    return result.scalar_one()


async def get_dashboard_stats(db: AsyncSession) -> dict[str, Any]:
    """
    Get dashboard statistics for the last 24 hours.

    Returns:
        Dict with total_detections_24h, detections_by_channel,
        detections_by_verdict, top_threats.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    # Total detections in 24h
    total_result = await db.execute(
        select(func.count(Detection.id)).where(Detection.created_at >= cutoff)
    )
    total_24h = total_result.scalar() or 0

    # By channel
    channel_result = await db.execute(
        select(Detection.channel, func.count(Detection.id))
        .where(Detection.created_at >= cutoff)
        .group_by(Detection.channel)
    )
    by_channel = {row[0]: row[1] for row in channel_result.all()}

    # By verdict
    verdict_result = await db.execute(
        select(Detection.verdict, func.count(Detection.id))
        .where(Detection.created_at >= cutoff)
        .group_by(Detection.verdict)
    )
    by_verdict = {row[0]: row[1] for row in verdict_result.all()}

    # Top threats (high confidence phishing/suspicious)
    top_result = await db.execute(
        select(Detection)
        .where(
            Detection.created_at >= cutoff,
            Detection.verdict.in_(["PHISHING", "SUSPICIOUS"]),
        )
        .order_by(Detection.confidence.desc())
        .limit(10)
    )
    top_threats = top_result.scalars().all()

    return {
        "total_detections_24h": total_24h,
        "detections_by_channel": by_channel,
        "detections_by_verdict": by_verdict,
        "top_threats": [
            {
                "id": str(t.id),
                "channel": t.channel,
                "threat_type": t.threat_type,
                "confidence": t.confidence,
                "verdict": t.verdict,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in top_threats
        ],
    }


async def resolve_detection(
    db: AsyncSession, detection_id: uuid.UUID
) -> Optional[Detection]:
    """Mark a detection as resolved."""
    await db.execute(
        update(Detection)
        .where(Detection.id == detection_id)
        .values(is_resolved=True)
    )
    await db.commit()
    return await get_detection_by_id(db, detection_id)
