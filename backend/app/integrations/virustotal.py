"""
PhishGuard AI OmniGuard — VirusTotal Integration
URL/domain reputation checking with Redis caching.
"""

from typing import Any, Optional

import httpx

from app.core.cache import cache
from app.core.logger import get_logger
from app.core.security import hash_input
from app.config import settings

logger = get_logger("integrations.virustotal")


class VirusTotalClient:
    """VirusTotal API client with caching and graceful error handling."""

    BASE_URL = "https://www.virustotal.com/api/v3"

    def __init__(self) -> None:
        self._api_key = settings.VIRUSTOTAL_API_KEY

    async def check_url(self, url: str) -> Optional[dict[str, Any]]:
        """
        Check URL reputation on VirusTotal.
        Cached in Redis for 3600s with key "vt:{sha256(url)}".
        Returns None on API error or rate limit (never crashes).

        Args:
            url: URL to check.

        Returns:
            Dict with reputation data or None on failure.
        """
        if not self._api_key or self._api_key == "your_key_here":
            logger.info("VirusTotal API key not configured, skipping")
            return None

        # Check cache first
        cache_key = f"vt:{hash_input(url)}"
        cached = await cache.get(cache_key)
        if cached is not None:
            logger.info("VirusTotal cache hit", extra={"extra_data": {"url_hash": hash_input(url)[:16]}})
            return cached

        try:
            url_id = httpx.URL(url).host
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/domains/{url_id}",
                    headers={"x-apikey": self._api_key},
                )

                if response.status_code == 200:
                    data = response.json()
                    result = self._parse_response(data)
                    await cache.set(cache_key, result, ttl=3600)
                    return result

                elif response.status_code == 429:
                    logger.warning("VirusTotal rate limit hit")
                    return None

                else:
                    logger.warning(
                        "VirusTotal API error",
                        extra={"extra_data": {"status": response.status_code}},
                    )
                    return None

        except httpx.TimeoutException:
            logger.warning("VirusTotal request timed out")
            return None
        except Exception as e:
            logger.error(
                "VirusTotal check failed",
                extra={"extra_data": {"error": str(e)}},
            )
            return None

    def _parse_response(self, data: dict) -> dict[str, Any]:
        """Parse VirusTotal API response into a simplified dict."""
        try:
            attributes = data.get("data", {}).get("attributes", {})
            last_analysis_stats = attributes.get("last_analysis_stats", {})

            malicious = last_analysis_stats.get("malicious", 0)
            suspicious = last_analysis_stats.get("suspicious", 0)
            total = sum(last_analysis_stats.values()) if last_analysis_stats else 1

            community_score = attributes.get("reputation", 0)

            return {
                "malicious_count": malicious,
                "suspicious_count": suspicious,
                "total_scanners": total,
                "threat_score": round(
                    ((malicious + suspicious) / max(total, 1)) * 100, 2
                ),
                "community_score": community_score,
                "categories": attributes.get("categories", {}),
            }
        except Exception:
            return {"threat_score": 0, "error": "parse_failed"}


virustotal_client = VirusTotalClient()
