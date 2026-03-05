"""
PhishGuard AI OmniGuard — Whisper Transcriber
Transcribes audio files using OpenAI Whisper (with graceful fallback).
"""

import asyncio
from dataclasses import dataclass, field
from typing import List, Optional

from app.core.logger import get_logger

logger = get_logger("transcriber")


@dataclass
class TranscriptSegment:
    start: float
    end: float
    text: str


@dataclass
class TranscriptResult:
    text: str = ""
    language: str = "en"
    segments: List[TranscriptSegment] = field(default_factory=list)


class WhisperTranscriber:
    """Whisper-based audio transcription with fallback."""

    def __init__(self, model_name: str = "base"):
        self._model = None
        self._model_name = model_name

    def _load_model(self):
        """Lazy-load the Whisper model."""
        if self._model is not None:
            return
        try:
            import whisper
            logger.info(f"Loading Whisper model: {self._model_name}")
            self._model = whisper.load_model(self._model_name)
            logger.info("Whisper model loaded successfully")
        except ImportError:
            logger.warning("openai-whisper not installed — transcription unavailable")
            self._model = None
        except Exception as e:
            logger.error(f"Whisper model loading failed: {e}")
            self._model = None

    async def transcribe(self, audio_path: str) -> TranscriptResult:
        """Transcribe audio file asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._transcribe_sync, audio_path)

    def _transcribe_sync(self, audio_path: str) -> TranscriptResult:
        """Synchronous transcription (runs in executor)."""
        self._load_model()

        if self._model is None:
            logger.warning("Whisper model not available — returning placeholder transcript")
            return TranscriptResult(
                text="[Transcription unavailable — Whisper model not loaded]",
                language="en",
                segments=[],
            )

        try:
            result = self._model.transcribe(
                audio_path,
                language=None,  # Auto-detect
                verbose=False,
            )

            segments = []
            for seg in result.get("segments", []):
                segments.append(TranscriptSegment(
                    start=seg["start"],
                    end=seg["end"],
                    text=seg["text"].strip(),
                ))

            return TranscriptResult(
                text=result.get("text", "").strip(),
                language=result.get("language", "en"),
                segments=segments,
            )
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return TranscriptResult(
                text=f"[Transcription error: {str(e)[:100]}]",
                language="en",
                segments=[],
            )
