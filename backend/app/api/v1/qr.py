"""
PhishGuard AI OmniGuard — QR Code Decode Endpoint
POST /qr/decode — QR image → decode → URL analysis.
"""

import time

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.logger import get_logger
from app.core.security import hash_input, validate_url
from app.db.crud import log_detection
from app.dependencies import get_db
from app.schemas.qr import QRAnalysisResponse
from app.schemas.url import URLAnalysisResponse

logger = get_logger("api.qr")
router = APIRouter()


@router.post("/qr/decode", response_model=QRAnalysisResponse)
async def decode_qr(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> QRAnalysisResponse:
    """
    Decode a QR code image and analyze any embedded URLs.
    Accepts PNG, JPG, WEBP images.
    """
    start_time = time.time()

    # Validate file type
    filename = file.filename or ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("png", "jpg", "jpeg", "webp", "bmp"):
        raise HTTPException(status_code=400, detail="Invalid image format. Accepted: PNG, JPG, WEBP")

    content = await file.read()

    decoded_content = ""
    content_type = "text"

    try:
        import cv2
        import numpy as np
        from pyzbar.pyzbar import decode as pyzbar_decode

        # Decode QR from image
        nparr = np.frombuffer(content, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Could not read image")

        decoded_objects = pyzbar_decode(img)

        if not decoded_objects:
            return QRAnalysisResponse(
                decoded_content="No QR code found in image",
                content_type="none",
                threat_score=0,
                verdict="UNKNOWN",
                recommendation="No QR code detected in the uploaded image.",
            )

        decoded_content = decoded_objects[0].data.decode("utf-8", errors="replace")

    except ImportError:
        logger.warning("pyzbar/opencv not available, returning stub")
        decoded_content = "QR decoding library not available"
        return QRAnalysisResponse(
            decoded_content=decoded_content,
            content_type="error",
            threat_score=0,
            verdict="UNKNOWN",
            recommendation="QR decoding libraries are not installed.",
        )

    # Determine content type
    url_analysis = None
    threat_score = 0.0
    verdict = "SAFE"
    recommendation = "Content appears safe."

    if validate_url(decoded_content):
        content_type = "url"
        # Run URL classifier
        from app.ml.url_classifier import URLClassifier
        classifier = URLClassifier.load(settings.URL_MODEL_PATH)
        prediction = classifier.predict(decoded_content)

        url_analysis = URLAnalysisResponse(
            url=decoded_content,
            score=prediction.score,
            verdict=prediction.verdict,
            threat_type=prediction.threat_type,
            confidence=prediction.score,
            top_signals=prediction.top_signals[:5],
            analysis_ms=int((time.time() - start_time) * 1000),
        )
        threat_score = prediction.score
        verdict = prediction.verdict

        if verdict == "PHISHING":
            recommendation = f"⚠ DANGER: This QR code links to a phishing site. DO NOT visit: {decoded_content[:80]}"
        elif verdict == "SUSPICIOUS":
            recommendation = f"⚡ CAUTION: This QR code links to a suspicious URL. Verify before visiting."

    elif decoded_content.replace("+", "").replace("-", "").replace(" ", "").isdigit():
        content_type = "phone"
        recommendation = f"Decoded phone number: {decoded_content}. Verify before calling."
    else:
        content_type = "text"

    # Log detection
    await log_detection(
        db=db,
        channel="qr",
        threat_type="QR Code Analysis",
        confidence=threat_score,
        verdict=verdict,
        input_hash=hash_input(decoded_content),
        metadata={"decoded_preview": decoded_content[:100], "content_type": content_type},
    )

    # Broadcast
    try:
        from app.api.v1.dashboard import broadcast_detection
        await broadcast_detection({
            "channel": "qr",
            "threat_type": "QR Code Analysis",
            "confidence": threat_score,
            "verdict": verdict,
            "input_preview": decoded_content[:80],
        })
    except Exception:
        pass

    return QRAnalysisResponse(
        decoded_content=decoded_content,
        content_type=content_type,
        url_analysis=url_analysis,
        threat_score=threat_score,
        verdict=verdict,
        recommendation=recommendation,
    )
