"""
PhishGuard AI OmniGuard — Social Engineering Classifier
Detects 7 manipulation tactic categories in any text.
"""

from dataclasses import dataclass, field
from typing import Optional

from app.core.logger import get_logger

logger = get_logger("ml.social_eng")


@dataclass
class SocialEngResult:
    """Result of social engineering analysis."""

    score: float = 0.0
    verdict: str = "SAFE"
    tactics_detected: list[str] = field(default_factory=list)
    confidence: float = 0.0


# Tactic detection patterns
TACTIC_PATTERNS: dict[str, list[str]] = {
    "False Urgency": [
        "urgent", "immediately", "act now", "expires today", "last chance",
        "limited time", "hurry", "deadline", "time sensitive", "running out",
        "expiring", "don't delay", "right away", "asap", "emergency",
    ],
    "False Authority": [
        "security team", "official notice", "government", "police", "cbi",
        "rbi", "tax department", "bank officer", "legal action", "court order",
        "compliance", "regulatory", "authorized", "verified by", "mandate",
    ],
    "OTP Request": [
        "otp", "one time password", "verification code", "share the code",
        "send code", "enter code", "confirm code", "sms code", "pin number",
    ],
    "Fear Induction": [
        "account suspended", "will be blocked", "legal action", "arrest warrant",
        "fraud detected", "unauthorized access", "security breach", "compromised",
        "your account will be", "penalty", "fine", "seized", "terminated",
    ],
    "Gift/Prize Scam": [
        "congratulations", "you won", "prize", "lottery", "gift card",
        "selected winner", "claim your", "free gift", "reward", "jackpot",
        "bonus", "lucky", "special offer", "exclusive deal",
    ],
    "Secrecy Request": [
        "do not tell", "don't share", "keep this confidential", "secret",
        "don't tell anyone", "between us", "private matter", "confidential",
        "do not discuss", "do not inform",
    ],
    "Credential Request": [
        "password", "credit card", "bank account", "ssn", "social security",
        "pan card", "aadhaar", "cvv", "login details", "username",
        "account number", "routing number", "debit card", "upi pin",
    ],
}


class SocialEngClassifier:
    """Pattern-based social engineering detector for 7 tactic categories."""

    def analyze(self, text: str) -> SocialEngResult:
        """
        Analyze text for social engineering tactics.

        Args:
            text: Input text to analyze.

        Returns:
            SocialEngResult with score, verdict, and detected tactics.
        """
        if not text:
            return SocialEngResult()

        text_lower = text.lower()
        detected_tactics: list[str] = []
        total_matches = 0

        for tactic, patterns in TACTIC_PATTERNS.items():
            matches = sum(1 for p in patterns if p in text_lower)
            if matches > 0:
                detected_tactics.append(tactic)
                total_matches += matches

        # Calculate score based on number of tactics and matches
        if not detected_tactics:
            return SocialEngResult(score=0, verdict="SAFE", confidence=80)

        # Base score from tactic count
        score = min(len(detected_tactics) * 15 + total_matches * 5, 100)

        # Verdict
        if score >= 70:
            verdict = "PHISHING"
        elif score >= 40:
            verdict = "SUSPICIOUS"
        else:
            verdict = "SAFE"

        return SocialEngResult(
            score=score,
            verdict=verdict,
            tactics_detected=detected_tactics,
            confidence=score,
        )
