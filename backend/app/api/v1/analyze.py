"""
PhishGuard AI OmniGuard — Analysis API Endpoints
POST /analyze/url, /analyze/email, /analyze/text
"""

import asyncio
import time
from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from tldextract import extract as tld_extract

from app.config import settings
from app.core.logger import get_logger
from app.core.rate_limiter import limiter
from app.core.security import (
    clean_url,
    contains_keyword,
    extract_urls,
    hash_input,
    sanitize_input,
    validate_url,
)
from app.db.crud import log_detection
from app.dependencies import get_db
from app.integrations.virustotal import virustotal_client
from app.integrations.whois_client import whois_client
from app.schemas.email import EmailAnalysisRequest, EmailAnalysisResponse
from app.schemas.url import URLAnalysisRequest, URLAnalysisResponse

logger = get_logger("api.analyze")
router = APIRouter()


def _get_url_classifier():
    """Get or create the URL classifier singleton."""
    from app.ml.url_classifier import URLClassifier

    if not hasattr(_get_url_classifier, "_instance"):
        _get_url_classifier._instance = URLClassifier.load(settings.URL_MODEL_PATH)
    return _get_url_classifier._instance


@router.post("/analyze/url", response_model=URLAnalysisResponse)
@limiter.limit(settings.RATE_LIMIT)
async def analyze_url(
    request: Request,
    body: URLAnalysisRequest,
    db: AsyncSession = Depends(get_db),
) -> URLAnalysisResponse:
    """
    Analyze a URL for phishing threats.
    Combines ML prediction + VirusTotal score + WHOIS age.
    """
    start_time = time.time()
    url = clean_url(body.url)

    if not validate_url(url):
        # Still return a response, not an error — let the user see the result
        return URLAnalysisResponse(
            url=url,
            score=50.0,
            verdict="UNKNOWN",
            threat_type="Invalid URL",
            confidence=0.0,
            top_signals=["URL format could not be validated"],
            analysis_ms=int((time.time() - start_time) * 1000),
        )

    # Run ML classifier
    classifier = _get_url_classifier()
    prediction = classifier.predict(url)

    # Run external enrichment in parallel
    domain = tld_extract(url).registered_domain or ""
    vt_task = virustotal_client.check_url(url)
    whois_task = whois_client.get_domain_age_days(domain)
    vt_result, domain_age = await asyncio.gather(vt_task, whois_task)

    # Combine VT score into final score
    vt_score: Optional[float] = None
    final_score = prediction.score

    if vt_result and "threat_score" in vt_result:
        vt_score = vt_result["threat_score"]
        # Weighted average: 70% ML, 30% VT
        final_score = prediction.score * 0.7 + vt_score * 0.3
        final_score = round(final_score, 2)

    # Adjust signals based on domain age
    if domain_age is not None and domain_age < 30:
        prediction.top_signals.append(f"Domain is only {domain_age} days old")
        final_score = min(final_score + 10, 100)

    # Determine final verdict
    if final_score >= 70:
        verdict = "PHISHING"
    elif final_score >= 40:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    analysis_ms = int((time.time() - start_time) * 1000)

    # Log to database
    await log_detection(
        db=db,
        channel="url",
        threat_type=prediction.threat_type or "URL Analysis",
        confidence=final_score,
        verdict=verdict,
        input_hash=hash_input(url),
        metadata={
            "url_preview": url[:100],
            "vt_score": vt_score,
            "domain_age_days": domain_age,
            "features_used": len(prediction.features),
        },
        source_ip=request.client.host if request.client else None,
    )

    # Broadcast to WebSocket
    try:
        from app.api.v1.dashboard import broadcast_detection
        await broadcast_detection({
            "channel": "url",
            "threat_type": prediction.threat_type,
            "confidence": final_score,
            "verdict": verdict,
            "input_preview": url[:80],
            "top_signals": prediction.top_signals[:3],
        })
    except Exception:
        pass

    return URLAnalysisResponse(
        url=url,
        score=final_score,
        verdict=verdict,
        threat_type=prediction.threat_type,
        confidence=final_score,
        top_signals=prediction.top_signals[:5],
        domain_age_days=domain_age,
        virustotal_score=vt_score,
        analysis_ms=analysis_ms,
    )


@router.post("/analyze/email", response_model=EmailAnalysisResponse)
@limiter.limit(settings.RATE_LIMIT)
async def analyze_email(
    request: Request,
    body: EmailAnalysisRequest,
    db: AsyncSession = Depends(get_db),
) -> EmailAnalysisResponse:
    """
    Analyze email subject + body for phishing threats.
    Includes AI-generated content detection + URL analysis.
    """
    start_time = time.time()

    subject = sanitize_input(body.subject)
    email_body = sanitize_input(body.body)
    full_text = f"{subject}\n\n{email_body}"

    # Extract URLs from email body
    extracted_urls = extract_urls(body.body[:50000])

    # Run text classifier (heuristic for now, ML models loaded in Phase 3)
    text_score = _heuristic_email_score(subject, email_body)

    # Run URL analysis on top 3 URLs in parallel
    url_scores: list[URLAnalysisResponse] = []
    if extracted_urls:
        classifier = _get_url_classifier()
        for url in extracted_urls[:3]:
            pred = classifier.predict(url)
            url_scores.append(URLAnalysisResponse(
                url=url,
                score=pred.score,
                verdict=pred.verdict,
                threat_type=pred.threat_type,
                confidence=pred.score,
                top_signals=pred.top_signals[:3],
                analysis_ms=0,
            ))

    # Combine scores
    max_url_score = max((us.score for us in url_scores), default=0)
    final_score = max(text_score, max_url_score * 0.8)
    final_score = min(round(final_score, 2), 100)

    # Determine verdict
    if final_score >= 70:
        verdict = "PHISHING"
    elif final_score >= 40:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    # Generate top signals
    top_signals = _generate_email_signals(subject, email_body, url_scores)

    # Generate recommendation
    recommendation = _generate_recommendation(verdict)

    # Determine threat type
    threat_type = "Email Phishing" if verdict == "PHISHING" else (
        "Suspicious Email" if verdict == "SUSPICIOUS" else "Safe Email"
    )

    analysis_ms = int((time.time() - start_time) * 1000)

    # Log detection
    await log_detection(
        db=db,
        channel="email",
        threat_type=threat_type,
        confidence=final_score,
        verdict=verdict,
        input_hash=hash_input(full_text),
        metadata={
            "subject_preview": subject[:80],
            "urls_found": len(extracted_urls),
            "sender": body.sender_email,
        },
        source_ip=request.client.host if request.client else None,
    )

    # Broadcast
    try:
        from app.api.v1.dashboard import broadcast_detection
        await broadcast_detection({
            "channel": "email",
            "threat_type": threat_type,
            "confidence": final_score,
            "verdict": verdict,
            "input_preview": subject[:80],
            "top_signals": top_signals[:3],
        })
    except Exception:
        pass

    return EmailAnalysisResponse(
        score=final_score,
        verdict=verdict,
        threat_type=threat_type,
        confidence=final_score,
        ai_generated_probability=None,  # Will be added in Phase 3
        is_ai_generated=False,
        extracted_urls=extracted_urls,
        url_scores=url_scores,
        top_signals=top_signals,
        recommendation=recommendation,
        analysis_ms=analysis_ms,
    )


@router.post("/analyze/text")
@limiter.limit(settings.RATE_LIMIT)
async def analyze_text(
    request: Request,
    body: dict,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Analyze any text for social engineering threats.
    Used by WhatsApp bot and general text analysis.
    """
    start_time = time.time()
    raw_text = str(body.get("text") or "")[:50000]
    text = sanitize_input(raw_text)
    channel = body.get("channel", "text")

    if not text:
        return {
            "score": 0,
            "verdict": "UNKNOWN",
            "threat_type": "No input",
            "analysis_ms": 0,
        }

    # Extract and analyze URLs
    urls = extract_urls(raw_text)
    url_scores = []
    classifier = _get_url_classifier()

    for url in urls[:3]:
        pred = classifier.predict(url)
        url_scores.append({
            "url": url,
            "score": pred.score,
            "verdict": pred.verdict,
        })

    # Heuristic text scoring
    text_score = _heuristic_text_score(text)
    max_url_score = max((us["score"] for us in url_scores), default=0)
    final_score = max(text_score, max_url_score * 0.8)
    final_score = min(round(final_score, 2), 100)

    verdict = "PHISHING" if final_score >= 70 else (
        "SUSPICIOUS" if final_score >= 40 else "SAFE"
    )

    analysis_ms = int((time.time() - start_time) * 1000)

    # Log
    await log_detection(
        db=db,
        channel=channel,
        threat_type="Social Engineering" if verdict != "SAFE" else "Safe Message",
        confidence=final_score,
        verdict=verdict,
        input_hash=hash_input(text),
        metadata={"text_preview": text[:100], "urls_found": len(urls)},
        source_ip=request.client.host if request.client else None,
    )

    return {
        "score": final_score,
        "verdict": verdict,
        "threat_type": "Social Engineering" if verdict != "SAFE" else "Safe Message",
        "confidence": final_score,
        "url_scores": url_scores,
        "top_signals": _generate_text_signals(text),
        "recommendation": _generate_recommendation(verdict),
        "analysis_ms": analysis_ms,
    }


# === Heuristic Helpers ===

def _heuristic_email_score(subject: str, body: str) -> float:
    """Heuristic email scoring (used until ML models are loaded)."""
    score = 0.0
    combined = f"{subject} {body}".lower()

    # Urgency keywords
    urgency_words = ["urgent", "immediately", "suspended", "verify now", "act now",
                     "your account", "limited time", "expires", "unauthorized"]
    for word in urgency_words:
        if contains_keyword(combined, word):
            score += 8

    # Authority impersonation
    authority_words = ["security team", "paypal", "amazon", "microsoft", "apple",
                       "bank", "irs", "police", "government"]
    for word in authority_words:
        if contains_keyword(combined, word):
            score += 6

    # Credential request
    cred_words = ["password", "ssn", "credit card", "otp", "pin", "cvv",
                  "social security", "login credential"]
    for word in cred_words:
        if contains_keyword(combined, word):
            score += 10

    # Call to action
    cta_words = ["click here", "click below", "click the link", "download",
                 "open attachment", "verify your"]
    for word in cta_words:
        if contains_keyword(combined, word):
            score += 5

    return min(score, 100)


def _heuristic_text_score(text: str) -> float:
    """Heuristic text scoring for generic messages."""
    score = 0.0
    text_lower = text.lower()

    scam_patterns = [
        "congratulations you won", "claim your prize", "earn from home",
        "kyc update", "pan card", "aadhaar", "upi",
        "otp", "do not share", "click here", "limited offer",
        "free gift", "lottery", "selected winner",
    ]

    for pattern in scam_patterns:
        if contains_keyword(text_lower, pattern):
            score += 12

    if len(text) < 20:
        score -= 20

    return max(min(score, 100), 0)


def _generate_email_signals(subject: str, body: str, url_scores: list) -> list[str]:
    """Generate human-readable signals from email analysis."""
    signals = []
    combined = f"{subject} {body}".lower()

    if any(contains_keyword(combined, w) for w in ["urgent", "immediately", "act now"]):
        signals.append("Urgency language detected")
    if any(contains_keyword(combined, w) for w in ["paypal", "amazon", "bank", "microsoft"]):
        signals.append("Brand impersonation detected")
    if any(contains_keyword(combined, w) for w in ["password", "otp", "ssn", "credit card"]):
        signals.append("Credential request detected")
    if any(contains_keyword(combined, w) for w in ["click here", "click below"]):
        signals.append("Suspicious call-to-action")
    if any(us.verdict == "PHISHING" for us in url_scores):
        signals.append("Email contains phishing URLs")

    return signals[:5]


def _generate_text_signals(text: str) -> list[str]:
    """Generate signals from text analysis."""
    signals = []
    text_lower = text.lower()

    if contains_keyword(text_lower, "otp") or contains_keyword(text_lower, "do not share"):
        signals.append("OTP/credential request detected")
    if contains_keyword(text_lower, "click here") or contains_keyword(text_lower, "click the link"):
        signals.append("Suspicious link prompt")
    if contains_keyword(text_lower, "congratulations") or contains_keyword(text_lower, "winner"):
        signals.append("Prize/lottery scam pattern")
    if contains_keyword(text_lower, "kyc") or contains_keyword(text_lower, "aadhaar"):
        signals.append("Fake KYC/government scheme")
    if contains_keyword(text_lower, "earn") and contains_keyword(text_lower, "home"):
        signals.append("Work-from-home scam pattern")

    return signals[:5]


def _generate_recommendation(verdict: str) -> str:
    """Generate a recommendation based on verdict."""
    if verdict == "PHISHING":
        return "DO NOT click any links or provide any personal information. This appears to be a phishing attempt. Report and delete."
    elif verdict == "SUSPICIOUS":
        return "Exercise caution. Verify the sender through an independent channel before taking action."
    else:
        return "No threats detected. Stay vigilant."
