"""
PhishGuard AI OmniGuard — Text Classifier
Two-stage email phishing classifier: TF-IDF fast pass → DistilBERT for uncertain cases.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from app.core.logger import get_logger

logger = get_logger("ml.text_classifier")


@dataclass
class TextPrediction:
    """Result of text classification."""

    score: float = 0.0
    verdict: str = "UNKNOWN"
    threat_type: str = ""
    confidence: float = 0.0
    used_bert: bool = False


class TextClassifier:
    """Two-stage text classifier: TF-IDF + DistilBERT."""

    def __init__(self) -> None:
        self._tfidf_model = None
        self._bert_model = None
        self._is_loaded = False

    @classmethod
    def load(cls, model_path: str) -> "TextClassifier":
        """Load trained models from disk."""
        instance = cls()
        path = Path(model_path)

        if path.exists():
            try:
                import joblib
                instance._tfidf_model = joblib.load(path)
                instance._is_loaded = True
                logger.info("Text classifier loaded", extra={"extra_data": {"path": model_path}})
            except Exception as e:
                logger.warning("Failed to load text classifier", extra={"extra_data": {"error": str(e)}})

        return instance

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    def predict(self, text: str) -> TextPrediction:
        """
        Classify text as phishing or legitimate.
        Stage 1: TF-IDF (fast). Stage 2: DistilBERT (if uncertain).
        """
        if not text:
            return TextPrediction(score=0, verdict="UNKNOWN", confidence=0)

        # If model not loaded, use heuristic
        if not self._is_loaded:
            return self._heuristic_predict(text)

        try:
            # Stage 1: TF-IDF
            proba = self._tfidf_model.predict_proba([text])[0]
            phishing_prob = float(proba[1]) if len(proba) > 1 else float(proba[0])

            # If confident enough, return immediately
            if phishing_prob > 0.8 or phishing_prob < 0.2:
                score = round(phishing_prob * 100, 2)
                return TextPrediction(
                    score=score,
                    verdict=self._score_to_verdict(score),
                    threat_type="Email Phishing" if score >= 70 else "Safe Email",
                    confidence=score,
                    used_bert=False,
                )

            # Stage 2: DistilBERT for uncertain range (0.2-0.8)
            # Will be fully implemented in Phase 3.2
            score = round(phishing_prob * 100, 2)
            return TextPrediction(
                score=score,
                verdict=self._score_to_verdict(score),
                threat_type="Uncertain Classification",
                confidence=score,
                used_bert=False,
            )

        except Exception as e:
            logger.error("Text prediction failed", extra={"extra_data": {"error": str(e)}})
            return self._heuristic_predict(text)

    def _heuristic_predict(self, text: str) -> TextPrediction:
        """Heuristic fallback scoring."""
        text_lower = text.lower()
        score = 0.0

        phishing_indicators = [
            ("urgent", 8), ("verify your account", 15), ("suspended", 12),
            ("click here", 10), ("password", 10), ("login", 5),
            ("confirm your", 10), ("unauthorized", 12), ("immediately", 8),
            ("security alert", 12), ("act now", 10), ("limited time", 8),
        ]

        for keyword, weight in phishing_indicators:
            if keyword in text_lower:
                score += weight

        score = min(score, 100)
        return TextPrediction(
            score=score,
            verdict=self._score_to_verdict(score),
            threat_type="Heuristic Analysis",
            confidence=score,
            used_bert=False,
        )

    def _score_to_verdict(self, score: float) -> str:
        if score >= 70:
            return "PHISHING"
        elif score >= 40:
            return "SUSPICIOUS"
        return "SAFE"
