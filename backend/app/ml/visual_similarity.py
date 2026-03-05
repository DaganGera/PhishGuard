"""
PhishGuard AI OmniGuard — Visual Similarity Checker
pHash comparison against brand reference library.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.core.logger import get_logger

logger = get_logger("ml.visual_similarity")


@dataclass
class VisualMatch:
    """Result of visual similarity check."""

    matched_brand: Optional[str] = None
    similarity_score: float = 0.0
    is_suspicious: bool = False


class VisualSimilarityChecker:
    """pHash-based visual similarity check against brand reference library."""

    def __init__(self) -> None:
        self._brand_hashes: dict[str, str] = {}
        self._is_loaded = False

    def load(self, hashes_path: str) -> "VisualSimilarityChecker":
        """Load brand pHash library from JSON."""
        path = Path(hashes_path)

        if path.exists():
            try:
                import json
                with open(path) as f:
                    self._brand_hashes = json.load(f)
                self._is_loaded = True
                logger.info(f"Loaded {len(self._brand_hashes)} brand hashes")
            except Exception as e:
                logger.warning(f"Failed to load brand hashes: {e}")

        return self

    def compare(self, screenshot_path: str) -> VisualMatch:
        """
        Compare screenshot against brand reference library.

        Args:
            screenshot_path: Path to the screenshot image.

        Returns:
            VisualMatch with matched brand and similarity score.
        """
        if not self._is_loaded or not self._brand_hashes:
            return VisualMatch()

        try:
            import imagehash
            from PIL import Image

            img = Image.open(screenshot_path)
            img_hash = imagehash.phash(img)

            best_match = None
            best_score = 0.0

            for brand, ref_hash_str in self._brand_hashes.items():
                ref_hash = imagehash.hex_to_hash(ref_hash_str)
                distance = img_hash - ref_hash
                # Convert hamming distance to similarity (0-1)
                similarity = 1.0 - (distance / 64.0)

                if similarity > best_score:
                    best_score = similarity
                    best_match = brand

            is_suspicious = best_score >= 0.85
            return VisualMatch(
                matched_brand=best_match if is_suspicious else None,
                similarity_score=best_score,
                is_suspicious=is_suspicious,
            )

        except Exception as e:
            logger.warning(f"Visual similarity check failed: {e}")
            return VisualMatch()
