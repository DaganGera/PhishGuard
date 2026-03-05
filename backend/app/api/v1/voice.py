"""
PhishGuard AI OmniGuard — Voice Analysis Endpoint
POST /voice/analyze — audio file → Whisper STT → vishing classifier.
"""

import time

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import get_logger
from app.core.security import hash_input
from app.db.crud import log_detection
from app.dependencies import get_db
from app.schemas.voice import VoiceAnalysisResponse

logger = get_logger("api.voice")
router = APIRouter()

ALLOWED_AUDIO_FORMATS = {"audio/mpeg", "audio/wav", "audio/x-wav", "audio/mp4",
                         "audio/x-m4a", "audio/mp3", "audio/wave"}
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB


@router.post("/voice/analyze", response_model=VoiceAnalysisResponse)
async def analyze_voice(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> VoiceAnalysisResponse:
    """
    Analyze voice recording for vishing threats.
    Accepts MP3, WAV, M4A up to 25MB.
    """
    start_time = time.time()

    # Validate file type
    content_type = file.content_type or ""
    filename = file.filename or ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext not in ("mp3", "wav", "m4a", "wave") and content_type not in ALLOWED_AUDIO_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Invalid audio format. Accepted: MP3, WAV, M4A (max 25MB)",
        )

    # Read file content
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum 25MB.")

    # Placeholder: In Phase 5, this will use Whisper + BERT
    # For now, return a demo response
    transcript = "[Voice analysis will be available when Whisper model is loaded]"
    vishing_score = 0.0
    tactics: list[str] = []
    verdict = "SAFE"

    try:
        # Attempt to use vishing classifier if available
        from app.ml.vishing_classifier import VishingClassifier
        if hasattr(VishingClassifier, '_instance') and VishingClassifier._instance:
            pass  # Will be implemented in Phase 5
    except ImportError:
        pass

    analysis_ms = int((time.time() - start_time) * 1000)

    # Log detection
    await log_detection(
        db=db,
        channel="voice",
        threat_type="Vishing Analysis",
        confidence=vishing_score,
        verdict=verdict,
        input_hash=hash_input(content.hex()[:100]),
        metadata={"filename": filename, "size_bytes": len(content)},
    )

    return VoiceAnalysisResponse(
        score=vishing_score,
        verdict=verdict,
        transcript=transcript,
        language="en",
        segments=[],
        tactics_detected=tactics,
        impersonated_entity=None,
        highlighted_segments=[],
        recommendation="Voice analysis module will be fully functional after Whisper model loading.",
        analysis_ms=analysis_ms,
    )
