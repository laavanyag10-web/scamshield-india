"""Rate limiting setup using SlowAPI."""

from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, headers_enabled=True)


async def rate_limit_exceeded_handler(
    request: Request, exc: RateLimitExceeded
) -> JSONResponse:
    """Return a friendly 429 JSON error when rate limit is exceeded."""
    return JSONResponse(
        status_code=429,
        content={
            "detail": (
                "You have reached the hourly check limit to keep this free service fair "
                "for everyone. Please wait a little while before trying again."
            ),
            "retry_after": getattr(exc, "retry_after", 60),
        },
    )
