"""
PhishGuard AI OmniGuard — Security Utilities
Input sanitization, hashing, and URL validation.
"""

import hashlib
import ipaddress
import re
import socket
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


def clean_url(url: str) -> str:
    """
    Trim a URL and drop control characters.

    Unlike sanitize_input, this does not HTML-escape: turning "&" into "&amp;"
    would change the URL being analyzed.
    """
    return re.sub(r"[\x00-\x1f\x7f]", "", url or "").strip()


def is_public_url(url: str) -> bool:
    """
    True if every address the URL's host resolves to is on the public internet.
    Used to stop the crawler from reaching internal services.
    """
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        infos = socket.getaddrinfo(parsed.hostname, parsed.port or 80, type=socket.SOCK_STREAM)
        addresses = [ipaddress.ip_address(info[4][0].split("%")[0]) for info in infos]
    except (ValueError, OSError):
        return False
    return bool(addresses) and all(a.is_global and not a.is_multicast for a in addresses)


def contains_keyword(text: str, keyword: str) -> bool:
    """True if the keyword (or its plural) appears as whole words, ignoring case."""
    return re.search(rf"(?<!\w){re.escape(keyword)}s?(?!\w)", text, re.IGNORECASE) is not None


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
    # HTML email writes "&" in links as "&amp;"
    urls = url_pattern.findall(text.replace("&amp;", "&"))
    return [url for url in urls if validate_url(url)]
