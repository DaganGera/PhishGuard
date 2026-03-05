"""
PhishGuard AI OmniGuard — Security Utilities
Input sanitization, hashing, and URL validation.
"""

import hashlib
import re
from urllib.parse import urlparse

import bleach


def sanitize_input(text: str) -> str:
    """
    Strip dangerous characters and HTML from input text.

    Args:
        text: Raw input text.

    Returns:
        Sanitized text safe for ML inference.
    """
    if not text:
        return ""

    # Strip HTML tags
    cleaned = bleach.clean(text, tags=[], strip=True)

    # Remove null bytes
    cleaned = cleaned.replace("\x00", "")

    # Limit length to prevent abuse (max 50KB)
    cleaned = cleaned[:50000]

    return cleaned.strip()


def hash_input(text: str) -> str:
    """
    Generate SHA-256 hex digest of input text.
    Used for logging without storing raw user data.

    Args:
        text: Raw input text.

    Returns:
        SHA-256 hex digest string.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_url(url: str) -> bool:
    """
    Validate that a string is a well-formed HTTP/HTTPS URL.

    Args:
        url: URL string to validate.

    Returns:
        True if the URL is valid, False otherwise.
    """
    try:
        parsed = urlparse(url)
        return all([
            parsed.scheme in ("http", "https"),
            parsed.netloc,
            len(url) <= 2048,
        ])
    except Exception:
        return False


def extract_urls(text: str) -> list[str]:
    """
    Extract all URLs from text content.

    Args:
        text: Text that may contain URLs.

    Returns:
        List of extracted URL strings.
    """
    url_pattern = re.compile(
        r'https?://[^\s<>"\')\]},;]+',
        re.IGNORECASE,
    )
    urls = url_pattern.findall(text)
    return [url for url in urls if validate_url(url)]
