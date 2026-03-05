"""
PhishGuard AI OmniGuard — AI Content Detector
GPTZero API + local SVM fallback for AI-generated text detection.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import httpx

from app.core.cache import cache
from app.core.logger import get_logger
from app.core.security import hash_input
from app.config import settings

logger = get_logger("ml.ai_detector")


@dataclass
class AIPrediction:
    """Result of AI content detection."""

    ai_probability: float = 0.0
    is_ai_generated: bool = False
    method: str = "none"
    perplexity: Optional[float] = None
    burstiness: Optional[float] = None


class AIContentDetector:
    """Detects AI-generated content via GPTZero API with SVM fallback."""

    def __init__(self) -> None:
        self._svm_model = None
        self._api_key = settings.GPTZERO_API_KEY
        self._is_loaded = False

    @classmethod
    def load(cls, model_path: str) -> "AIContentDetector":
        """Load the SVM fallback model."""
        instance = cls()
        path = Path(model_path)

        if path.exists():
            try:
                import joblib
                instance._svm_model = joblib.load(path)
                instance._is_loaded = True
                logger.info("AI detector SVM loaded")
            except Exception as e:
                logger.warning(f"Failed to load AI detector SVM: {e}")

        return instance

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    async def predict(self, text: str) -> AIPrediction:
        """
        Detect AI-generated content.
        Tries GPTZero first, falls back to SVM on error.
        """
        if not text or len(text) < 50:
            return AIPrediction()

        # Try GPTZero API first
        result = await self._detect_via_gptzero(text)
        if result:
            return result

        # Fall back to SVM
        return self._detect_via_svm(text)

    async def _detect_via_gptzero(self, text: str) -> Optional[AIPrediction]:
        """Call GPTZero API. Cached in Redis 1hr."""
        if not self._api_key or self._api_key == "your_key_here":
            return None

        cache_key = f"gptzero:{hash_input(text)}"
        cached = await cache.get(cache_key)
        if cached:
            return AIPrediction(**cached)

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://api.gptzero.me/v2/predict/text",
                    headers={"x-api-key": self._api_key},
                    json={"document": text},
                )

                if response.status_code == 200:
                    data = response.json()
                    documents = data.get("documents", [{}])
                    doc = documents[0] if documents else {}

                    result = AIPrediction(
                        ai_probability=doc.get("completely_generated_prob", 0.0),
                        is_ai_generated=doc.get("completely_generated_prob", 0.0) > 0.75,
                        method="gptzero",
                        perplexity=doc.get("average_generated_prob"),
                        burstiness=doc.get("burstiness"),
                    )

                    await cache.set(cache_key, {
                        "ai_probability": result.ai_probability,
                        "is_ai_generated": result.is_ai_generated,
                        "method": result.method,
                        "perplexity": result.perplexity,
                        "burstiness": result.burstiness,
                    }, ttl=3600)

                    return result

        except Exception as e:
            logger.warning(f"GPTZero API failed: {e}")

        return None

    def _detect_via_svm(self, text: str) -> AIPrediction:
        """Local SVM using stylometric features."""
        features = self._extract_stylometric_features(text)

        if self._svm_model:
            try:
                import numpy as np
                feature_array = np.array([list(features.values())])
                proba = self._svm_model.predict_proba(feature_array)[0]
                ai_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])

                return AIPrediction(
                    ai_probability=ai_prob,
                    is_ai_generated=ai_prob > 0.75,
                    method="svm",
                )
            except Exception as e:
                logger.warning(f"SVM prediction failed: {e}")

        # Heuristic fallback
        return self._heuristic_detect(features)

    def _extract_stylometric_features(self, text: str) -> dict[str, float]:
        """Extract stylometric features for SVM."""
        import re

        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        words = text.split()

        if not sentences or not words:
            return {
                "avg_sentence_length": 0, "sentence_length_variance": 0,
                "avg_word_length": 0, "type_token_ratio": 0,
                "punctuation_density": 0, "function_word_ratio": 0,
            }

        sentence_lengths = [len(s.split()) for s in sentences]
        avg_sent_len = sum(sentence_lengths) / len(sentence_lengths)

        import statistics
        sent_variance = statistics.variance(sentence_lengths) if len(sentence_lengths) > 1 else 0

        word_lengths = [len(w) for w in words]
        avg_word_len = sum(word_lengths) / len(word_lengths)

        unique_words = set(w.lower() for w in words)
        type_token_ratio = len(unique_words) / len(words)

        punct_count = sum(1 for c in text if c in '.,;:!?-()[]{}"\'/\\')
        punct_density = punct_count / len(text) if text else 0

        function_words = {"the", "a", "an", "is", "are", "was", "were", "be",
                         "been", "being", "have", "has", "had", "do", "does",
                         "did", "will", "would", "could", "should", "may",
                         "might", "shall", "can", "to", "of", "in", "for",
                         "on", "with", "at", "by", "from", "as", "into",
                         "through", "during", "before", "after", "and", "but",
                         "or", "nor", "not", "so", "yet", "both", "either",
                         "neither", "each", "every", "all", "any", "few",
                         "more", "most", "other", "some", "such", "no"}
        func_count = sum(1 for w in words if w.lower() in function_words)
        func_ratio = func_count / len(words)

        return {
            "avg_sentence_length": avg_sent_len,
            "sentence_length_variance": sent_variance,
            "avg_word_length": avg_word_len,
            "type_token_ratio": type_token_ratio,
            "punctuation_density": punct_density,
            "function_word_ratio": func_ratio,
        }

    def _heuristic_detect(self, features: dict[str, float]) -> AIPrediction:
        """Heuristic AI detection based on stylometric features."""
        score = 0.0

        # Low variance in sentence length suggests AI
        if features.get("sentence_length_variance", 10) < 3:
            score += 0.3

        # Very uniform word length suggests AI
        if features.get("type_token_ratio", 0.5) < 0.4:
            score += 0.2

        # High function word ratio can indicate AI
        if features.get("function_word_ratio", 0.3) > 0.45:
            score += 0.2

        return AIPrediction(
            ai_probability=min(score, 1.0),
            is_ai_generated=score > 0.75,
            method="heuristic",
        )
