"""
PhishGuard AI OmniGuard — Rate Limiter
FastAPI-native rate limiting middleware using slowapi.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

# Global rate limiter instance
limiter = Limiter(key_func=get_remote_address)
