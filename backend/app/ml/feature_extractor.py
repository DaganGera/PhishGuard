"""
PhishGuard AI OmniGuard — URL Feature Extractor
Extracts 38 structural features from a raw URL for ML classification.
Zero-day capable: no domain history required.
"""

import math
import re
from collections import Counter
from typing import Optional
from urllib.parse import parse_qs, urlparse

import tldextract

from app.core.logger import get_logger

logger = get_logger("ml.feature_extractor")

# TLD risk scores — higher = riskier
TLD_RISK_SCORES: dict[str, float] = {
    "tk": 1.0, "ml": 0.9, "ga": 0.9, "cf": 0.9, "gq": 0.9,
    "xyz": 0.8, "top": 0.8, "club": 0.7, "online": 0.7, "site": 0.7,
    "info": 0.6, "click": 0.6, "link": 0.6, "buzz": 0.6, "work": 0.6,
    "bid": 0.5, "trade": 0.5, "webcam": 0.5, "review": 0.5, "stream": 0.5,
    "net": 0.3, "org": 0.2, "edu": 0.05, "gov": 0.05,
    "com": 0.1, "co": 0.15, "io": 0.2, "dev": 0.15, "app": 0.15,
}

# Known brands for lookalike detection
BRAND_KEYWORDS: list[str] = [
    "paypal", "amazon", "google", "microsoft", "apple", "facebook",
    "linkedin", "twitter", "netflix", "dropbox", "instagram", "whatsapp",
    "bank", "secure", "login", "verify", "account", "update",
    "hdfc", "sbi", "icici", "citibank", "chase",
]

# URL shortener domains
SHORTENER_DOMAINS: set[str] = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "lnkd.in", "db.tt", "qr.ae", "rebrand.ly",
    "cutt.ly", "shorturl.at", "rb.gy",
}

# Suspicious words in URLs
SUSPICIOUS_WORDS: list[str] = [
    "login", "signin", "verify", "secure", "account", "update",
    "confirm", "banking", "password", "credential", "suspended",
    "urgent", "alert", "warning", "restore", "unlock", "validate",
    "authenticate", "identity", "support", "helpdesk",
]


def _shannon_entropy(text: str) -> float:
    """Calculate Shannon entropy of a string."""
    if not text:
        return 0.0
    counter = Counter(text)
    length = len(text)
    entropy = -sum(
        (count / length) * math.log2(count / length)
        for count in counter.values()
    )
    return round(entropy, 4)


def _has_ip_address(url: str) -> bool:
    """Check if URL uses an IP address instead of domain."""
    ip_pattern = re.compile(
        r'https?://(\d{1,3}\.){3}\d{1,3}'
    )
    return bool(ip_pattern.match(url))


class URLFeatureExtractor:
    """Extracts 38 structural features from a URL."""

    def extract(self, url: str) -> dict[str, float]:
        """
        Extract all 38 features from a URL.

        Args:
            url: Raw URL string.

        Returns:
            Dictionary of feature_name → feature_value.
        """
        try:
            parsed = urlparse(url)
            extracted = tldextract.extract(url)
            domain = extracted.registered_domain or parsed.netloc
            subdomain = extracted.subdomain
            tld = extracted.suffix
            path = parsed.path or ""
            query = parsed.query or ""

            features: dict[str, float] = {}

            # === URL Structure (10) ===
            features["url_length"] = float(len(url))
            features["num_dots"] = float(url.count("."))
            features["num_hyphens"] = float(url.count("-"))
            features["num_underscores"] = float(url.count("_"))
            features["num_slashes"] = float(url.count("/"))
            features["num_at_symbols"] = float(url.count("@"))
            features["num_digits"] = float(sum(c.isdigit() for c in url))
            features["digit_ratio"] = (
                features["num_digits"] / len(url) if len(url) > 0 else 0.0
            )
            features["has_ip_address"] = 1.0 if _has_ip_address(url) else 0.0
            features["num_subdomains"] = float(
                len(subdomain.split(".")) if subdomain else 0
            )

            # === Domain (8) ===
            features["domain_length"] = float(len(domain))
            features["tld_risk_score"] = TLD_RISK_SCORES.get(tld.lower(), 0.3)
            features["entropy"] = _shannon_entropy(domain)
            brand_matches = [
                kw for kw in BRAND_KEYWORDS
                if kw in domain.lower() or kw in subdomain.lower()
            ]
            features["has_brand_keyword"] = 1.0 if brand_matches else 0.0
            features["num_brand_keywords"] = float(len(brand_matches))
            features["is_subdomain_of_brand"] = 1.0 if any(
                kw in subdomain.lower() for kw in BRAND_KEYWORDS
            ) else 0.0
            features["has_consecutive_hyphens"] = 1.0 if "--" in domain else 0.0
            domain_digits = sum(c.isdigit() for c in domain)
            features["domain_digit_ratio"] = (
                domain_digits / len(domain) if len(domain) > 0 else 0.0
            )

            # === Path/Query (8) ===
            features["path_length"] = float(len(path))
            features["num_path_segments"] = float(
                len([s for s in path.split("/") if s])
            )
            features["query_length"] = float(len(query))
            features["num_query_params"] = float(len(parse_qs(query)))
            path_lower = path.lower()
            features["has_login_keyword"] = 1.0 if "login" in path_lower or "signin" in path_lower else 0.0
            features["has_verify_keyword"] = 1.0 if "verify" in path_lower or "confirm" in path_lower else 0.0
            features["has_secure_keyword"] = 1.0 if "secure" in path_lower or "security" in path_lower else 0.0
            features["has_update_keyword"] = 1.0 if "update" in path_lower or "upgrade" in path_lower else 0.0

            # === Protocol (4) ===
            features["is_https"] = 1.0 if parsed.scheme == "https" else 0.0
            features["has_port"] = 1.0 if parsed.port else 0.0
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            features["port_number_risk"] = (
                1.0 if port not in (80, 443, 8080, 8443) else 0.0
            )
            features["redirect_in_url"] = 1.0 if (
                "redirect" in url.lower() or "url=" in url.lower() or "next=" in url.lower()
            ) else 0.0

            # === Lexical (8) ===
            suspicious_count = sum(
                1 for word in SUSPICIOUS_WORDS if word in url.lower()
            )
            features["suspicious_word_count"] = float(suspicious_count)
            features["url_entropy"] = _shannon_entropy(url)
            special_chars = sum(
                1 for c in url if not c.isalnum() and c not in "/:."
            )
            features["ratio_special_chars"] = (
                special_chars / len(url) if len(url) > 0 else 0.0
            )
            full_domain = f"{subdomain}.{domain}" if subdomain else domain
            features["is_shortened_url"] = 1.0 if (
                full_domain.lower() in SHORTENER_DOMAINS
            ) else 0.0
            features["num_redirects_in_path"] = float(
                path.lower().count("redirect") + path.lower().count("redir")
            )
            features["has_encoded_chars"] = 1.0 if "%" in url else 0.0
            features["path_entropy"] = _shannon_entropy(path)
            features["has_double_slash"] = 1.0 if "//" in path else 0.0

            return features

        except Exception as e:
            logger.error(
                "Feature extraction failed",
                extra={"extra_data": {"url": url[:100], "error": str(e)}},
            )
            # Return zero features on error
            return {name: 0.0 for name in self._feature_names()}

    def _feature_names(self) -> list[str]:
        """Return ordered list of all 38 feature names."""
        return [
            # URL Structure (10)
            "url_length", "num_dots", "num_hyphens", "num_underscores",
            "num_slashes", "num_at_symbols", "num_digits", "digit_ratio",
            "has_ip_address", "num_subdomains",
            # Domain (8)
            "domain_length", "tld_risk_score", "entropy", "has_brand_keyword",
            "num_brand_keywords", "is_subdomain_of_brand", "has_consecutive_hyphens",
            "domain_digit_ratio",
            # Path/Query (8)
            "path_length", "num_path_segments", "query_length", "num_query_params",
            "has_login_keyword", "has_verify_keyword", "has_secure_keyword",
            "has_update_keyword",
            # Protocol (4)
            "is_https", "has_port", "port_number_risk", "redirect_in_url",
            # Lexical (8)
            "suspicious_word_count", "url_entropy", "ratio_special_chars",
            "is_shortened_url", "num_redirects_in_path", "has_encoded_chars",
            "path_entropy", "has_double_slash",
        ]

    @property
    def feature_names(self) -> list[str]:
        """Public accessor for feature names."""
        return self._feature_names()
