"""
PhishGuard AI OmniGuard — WHOIS Client
Domain age lookup with Redis caching.
"""

from datetime import datetime, timezone
from typing import Optional

from app.core.cache import cache
from app.core.logger import get_logger

logger = get_logger("integrations.whois")


class WHOISClient:
    """WHOIS lookup client with caching."""

    async def get_domain_age_days(self, domain: str) -> Optional[int]:
        """
        Get domain age in days via WHOIS lookup.
        Cached in Redis for 86400s (24hr).
        Returns None if WHOIS fails.

        Args:
            domain: Domain name to look up.

        Returns:
            Age in days or None on failure.
        """
        # Check cache first
        cache_key = f"whois:{domain}"
        cached = await cache.get(cache_key)
        if cached is not None:
            return cached.get("age_days")

        try:
            import whois

            w = whois.whois(domain)
            creation_date = w.creation_date

            if isinstance(creation_date, list):
                creation_date = creation_date[0]

            if creation_date:
                if isinstance(creation_date, str):
                    from dateutil import parser
                    creation_date = parser.parse(creation_date)

                age = (datetime.now(timezone.utc) - creation_date.replace(tzinfo=timezone.utc)).days
                result = {"age_days": age, "registrar": w.registrar}
                await cache.set(cache_key, result, ttl=86400)
                return age

            return None

        except Exception as e:
            logger.warning(
                "WHOIS lookup failed",
                extra={"extra_data": {"domain": domain, "error": str(e)}},
            )
            return None

    async def get_registrar(self, domain: str) -> Optional[str]:
        """Get domain registrar from cache or WHOIS."""
        cache_key = f"whois:{domain}"
        cached = await cache.get(cache_key)
        if cached is not None:
            return cached.get("registrar")

        # Trigger a full lookup
        await self.get_domain_age_days(domain)
        cached = await cache.get(cache_key)
        return cached.get("registrar") if cached else None


whois_client = WHOISClient()
