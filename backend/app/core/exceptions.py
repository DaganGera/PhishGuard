"""
PhishGuard AI OmniGuard — Custom Exceptions
Each exception maps to an HTTP status code for FastAPI error handling.
"""

from datetime import datetime, timezone


class PhishGuardError(Exception):
    """Base exception for PhishGuard application."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, message: str = "An internal error occurred") -> None:
        self.message = message
        self.timestamp = datetime.now(timezone.utc).isoformat()
        super().__init__(self.message)

    def to_dict(self) -> dict:
        return {
            "error": self.message,
            "code": self.error_code,
            "timestamp": self.timestamp,
        }


class ModelNotLoadedError(PhishGuardError):
    """Raised when an ML model is not loaded or unavailable."""

    status_code = 503
    error_code = "MODEL_NOT_LOADED"

    def __init__(self, model_name: str = "unknown") -> None:
        super().__init__(f"ML model '{model_name}' is not loaded or unavailable")


class ExternalAPIError(PhishGuardError):
    """Raised when an external API call fails."""

    status_code = 502
    error_code = "EXTERNAL_API_ERROR"

    def __init__(self, api_name: str = "unknown", detail: str = "") -> None:
        msg = f"External API '{api_name}' failed"
        if detail:
            msg += f": {detail}"
        super().__init__(msg)


class CrawlerTimeoutError(PhishGuardError):
    """Raised when the web crawler exceeds its timeout."""

    status_code = 504
    error_code = "CRAWLER_TIMEOUT"

    def __init__(self, url: str = "", timeout_s: int = 10) -> None:
        super().__init__(f"Crawler timed out after {timeout_s}s for URL: {url}")


class InvalidInputError(PhishGuardError):
    """Raised when user input is invalid or malicious."""

    status_code = 400
    error_code = "INVALID_INPUT"

    def __init__(self, detail: str = "Invalid input provided") -> None:
        super().__init__(detail)


class RateLimitExceededError(PhishGuardError):
    """Raised when rate limit is exceeded."""

    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"

    def __init__(self) -> None:
        super().__init__("Rate limit exceeded. Please try again later.")
