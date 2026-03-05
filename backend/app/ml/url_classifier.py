"""
PhishGuard AI OmniGuard — URL Classifier
XGBoost-based URL phishing classifier with graceful fallback.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import joblib
import numpy as np

from app.core.logger import get_logger
from app.ml.feature_extractor import URLFeatureExtractor

logger = get_logger("ml.url_classifier")


@dataclass
class URLPrediction:
    """Result of URL classification."""

    score: float  # 0-100 phishing confidence
    verdict: str  # PHISHING, SUSPICIOUS, SAFE, UNKNOWN
    features: dict[str, float] = field(default_factory=dict)
    top_signals: list[str] = field(default_factory=list)
    threat_type: str = ""


class URLClassifier:
    """XGBoost URL phishing classifier."""

    def __init__(self) -> None:
        self._model = None
        self._feature_extractor = URLFeatureExtractor()
        self._feature_names: list[str] = []
        self._is_loaded = False

    @classmethod
    def load(cls, model_path: str) -> "URLClassifier":
        """
        Load a trained model from disk.

        Args:
            model_path: Path to the .pkl model file.

        Returns:
            URLClassifier instance with loaded model.
        """
        instance = cls()
        path = Path(model_path)

        if not path.exists():
            logger.warning(
                "Model file not found, running in fallback mode",
                extra={"extra_data": {"path": model_path}},
            )
            return instance

        try:
            instance._model = joblib.load(path)
            instance._feature_names = instance._feature_extractor.feature_names
            instance._is_loaded = True
            logger.info(
                "URL classifier loaded",
                extra={"extra_data": {"path": model_path}},
            )
        except Exception as e:
            logger.error(
                "Failed to load URL classifier",
                extra={"extra_data": {"error": str(e)}},
            )

        return instance

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._is_loaded

    def predict(self, url: str) -> URLPrediction:
        """
        Predict phishing score for a URL.

        Args:
            url: URL to analyze.

        Returns:
            URLPrediction with score, verdict, features, and top signals.
        """
        # Extract features
        features = self._feature_extractor.extract(url)

        # Fallback if model not loaded — use heuristic scoring
        if not self._is_loaded or self._model is None:
            return self._heuristic_predict(url, features)

        try:
            # Prepare feature array in correct order
            feature_array = np.array([
                [features.get(name, 0.0) for name in self._feature_names]
            ])

            # Get prediction probability
            proba = self._model.predict_proba(feature_array)[0]
            phishing_score = round(float(proba[1]) * 100, 2)

            # Determine verdict
            verdict = self._score_to_verdict(phishing_score)

            # Get top signals
            top_signals = self._get_top_signals(features, phishing_score)

            # Determine threat type
            threat_type = self._determine_threat_type(features, url)

            return URLPrediction(
                score=phishing_score,
                verdict=verdict,
                features=features,
                top_signals=top_signals,
                threat_type=threat_type,
            )

        except Exception as e:
            logger.error(
                "URL prediction failed, using fallback",
                extra={"extra_data": {"url": url[:100], "error": str(e)}},
            )
            return self._heuristic_predict(url, features)

    def _heuristic_predict(self, url: str, features: dict[str, float]) -> URLPrediction:
        """
        Heuristic-based fallback when model is unavailable.
        Uses extracted features to calculate a basic risk score.
        """
        score = 0.0

        # High TLD risk
        score += features.get("tld_risk_score", 0) * 20

        # Brand keyword in URL (possible impersonation)
        if features.get("has_brand_keyword", 0) > 0:
            score += 15

        # No HTTPS
        if features.get("is_https", 0) == 0:
            score += 10

        # Suspicious words
        score += min(features.get("suspicious_word_count", 0) * 5, 20)

        # IP address as domain
        if features.get("has_ip_address", 0) > 0:
            score += 20

        # High entropy (randomized domain)
        if features.get("entropy", 0) > 4.0:
            score += 10

        # Long URL
        if features.get("url_length", 0) > 100:
            score += 5

        # URL shortener
        if features.get("is_shortened_url", 0) > 0:
            score += 15

        # Login/verify keywords in path
        if features.get("has_login_keyword", 0) > 0:
            score += 10
        if features.get("has_verify_keyword", 0) > 0:
            score += 10

        score = min(score, 100)
        verdict = self._score_to_verdict(score)
        top_signals = self._get_top_signals(features, score)

        return URLPrediction(
            score=score,
            verdict=verdict,
            features=features,
            top_signals=top_signals,
            threat_type="Heuristic Analysis",
        )

    def _score_to_verdict(self, score: float) -> str:
        """Convert numeric score to verdict string."""
        if score >= 70:
            return "PHISHING"
        elif score >= 40:
            return "SUSPICIOUS"
        elif score >= 0:
            return "SAFE"
        return "UNKNOWN"

    def _get_top_signals(self, features: dict[str, float], score: float) -> list[str]:
        """Identify the top contributing signals."""
        signals: list[str] = []

        if features.get("has_brand_keyword", 0) > 0:
            signals.append("Brand impersonation detected")
        if features.get("tld_risk_score", 0) >= 0.7:
            signals.append("High-risk TLD")
        if features.get("is_https", 0) == 0 and score > 40:
            signals.append("No HTTPS encryption")
        if features.get("has_ip_address", 0) > 0:
            signals.append("IP address used instead of domain")
        if features.get("suspicious_word_count", 0) >= 2:
            signals.append("Multiple suspicious keywords")
        if features.get("has_login_keyword", 0) > 0:
            signals.append("Login/credential page")
        if features.get("entropy", 0) > 4.0:
            signals.append("Randomized domain name")
        if features.get("is_shortened_url", 0) > 0:
            signals.append("URL shortener used")
        if features.get("has_encoded_chars", 0) > 0:
            signals.append("Encoded characters in URL")
        if features.get("redirect_in_url", 0) > 0:
            signals.append("Redirect parameter detected")

        return signals[:5]  # Top 5

    def _determine_threat_type(self, features: dict[str, float], url: str) -> str:
        """Determine the specific threat type."""
        url_lower = url.lower()

        if features.get("has_brand_keyword", 0) > 0:
            return "Brand Impersonation"
        if features.get("has_login_keyword", 0) > 0 or "password" in url_lower:
            return "Credential Harvesting"
        if features.get("is_shortened_url", 0) > 0:
            return "Obfuscated URL"
        if features.get("has_ip_address", 0) > 0:
            return "Suspicious Infrastructure"
        if features.get("tld_risk_score", 0) >= 0.7:
            return "High-Risk Domain"
        return "General Phishing"

    def warmup(self) -> None:
        """Run dummy predictions to warm up JIT compilation."""
        test_urls = [
            "https://google.com",
            "http://paypa1-verify.tk/login",
            "https://example.com/path?q=test",
        ]
        for url in test_urls:
            self.predict(url)
        logger.info("URL classifier warmup complete")
