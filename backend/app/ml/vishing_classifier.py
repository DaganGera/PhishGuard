"""
PhishGuard AI OmniGuard — Vishing Classifier
BERT-based classifier detecting manipulation tactics in voice transcripts.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from app.core.logger import get_logger
from app.ml.social_eng_classifier import SocialEngClassifier

logger = get_logger("ml.vishing")


@dataclass
class VishingAnalysis:
    """Result of vishing analysis."""

    score: float = 0.0
    verdict: str = "SAFE"  # VISHING, SUSPICIOUS, SAFE
    tactics_detected: list[str] = field(default_factory=list)
    impersonated_entity: Optional[str] = None
    highlighted_segments: list[dict] = field(default_factory=list)


class VishingClassifier:
    """Vishing tactic classifier using pattern matching (BERT in Phase 5)."""

    _instance: Optional["VishingClassifier"] = None

    def __init__(self) -> None:
        self._bert_model = None
        self._social_eng = SocialEngClassifier()
        self._is_loaded = False

    @classmethod
    def load(cls, model_path: str) -> "VishingClassifier":
        """Load vishing classifier model."""
        instance = cls()
        path = Path(model_path)

        if path.exists():
            try:
                # BERT model loading will be implemented in Phase 5
                instance._is_loaded = True
                logger.info("Vishing classifier loaded")
            except Exception as e:
                logger.warning(f"Failed to load vishing classifier: {e}")

        cls._instance = instance
        return instance

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    def analyze_transcript(self, transcript: str) -> VishingAnalysis:
        """
        Analyze a call transcript for vishing tactics.

        Detects: False Urgency, False Authority, OTP Request,
        Fear Induction, Gift/Prize Scam, Secrecy Request.
        """
        if not transcript:
            return VishingAnalysis()

        # Use social engineering classifier for tactic detection
        se_result = self._social_eng.analyze(transcript)

        # Entity detection
        entity = self._detect_entity(transcript)

        # Highlighted segments
        highlights = self._highlight_tactics(transcript)

        # Verdict mapping
        if se_result.score >= 70:
            verdict = "VISHING"
        elif se_result.score >= 40:
            verdict = "SUSPICIOUS"
        else:
            verdict = "SAFE"

        return VishingAnalysis(
            score=se_result.score,
            verdict=verdict,
            tactics_detected=se_result.tactics_detected,
            impersonated_entity=entity,
            highlighted_segments=highlights,
        )

    def _detect_entity(self, text: str) -> Optional[str]:
        """Detect impersonated entity in transcript."""
        text_lower = text.lower()

        entities = {
            "State Bank of India (SBI)": ["sbi", "state bank"],
            "HDFC Bank": ["hdfc"],
            "ICICI Bank": ["icici"],
            "Reserve Bank of India (RBI)": ["rbi", "reserve bank"],
            "Central Bureau of Investigation (CBI)": ["cbi"],
            "Income Tax Department": ["income tax", "tax department", "irs"],
            "PayPal": ["paypal"],
            "Amazon": ["amazon"],
            "Microsoft": ["microsoft", "windows support"],
            "Apple": ["apple", "icloud"],
            "Google": ["google"],
            "Police": ["police", "cyber crime", "cyber cell"],
        }

        for entity_name, keywords in entities.items():
            if any(kw in text_lower for kw in keywords):
                return entity_name

        return None

    def _highlight_tactics(self, text: str) -> list[dict]:
        """Find and highlight tactic segments in transcript."""
        from app.ml.social_eng_classifier import TACTIC_PATTERNS

        highlights = []
        text_lower = text.lower()

        for tactic, patterns in TACTIC_PATTERNS.items():
            for pattern in patterns:
                if pattern in text_lower:
                    # Find the context around the pattern
                    idx = text_lower.find(pattern)
                    start = max(0, idx - 20)
                    end = min(len(text), idx + len(pattern) + 20)
                    context = text[start:end]

                    highlights.append({
                        "text": context,
                        "tactic": tactic,
                        "confidence": 0.85,
                    })

        return highlights[:10]  # Top 10 highlights
