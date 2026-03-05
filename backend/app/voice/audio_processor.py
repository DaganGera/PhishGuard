"""
PhishGuard AI OmniGuard — Audio Processor
Validates and converts audio files for Whisper transcription.
"""

import os
from typing import Optional

from app.core.logger import get_logger

logger = get_logger("audio_processor")

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"}
MAX_FILE_SIZE_MB = 25


class AudioProcessor:
    """Validates and converts audio files for Whisper."""

    def validate_format(self, file_path: str) -> bool:
        """Check file extension and size."""
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            logger.warning(f"Invalid audio format: {ext}")
            return False

        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            logger.warning(f"Audio file too large: {size_mb:.1f}MB > {MAX_FILE_SIZE_MB}MB")
            return False

        return True

    def convert_to_whisper_format(self, file_path: str) -> Optional[str]:
        """Convert audio to WAV 16kHz mono for Whisper."""
        try:
            from pydub import AudioSegment

            audio = AudioSegment.from_file(file_path)
            audio = audio.set_frame_rate(16000).set_channels(1)

            output_path = file_path.rsplit(".", 1)[0] + "_processed.wav"
            audio.export(output_path, format="wav")
            logger.info(f"Audio converted: {file_path} -> {output_path}")
            return output_path
        except ImportError:
            logger.warning("pydub not installed — using original file")
            return file_path
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            return None
