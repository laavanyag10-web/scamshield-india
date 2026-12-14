"""Health endpoint."""

from fastapi import APIRouter, Request

from app.config import get_settings
from app.schemas.feedback import HealthResponse

router = APIRouter(tags=["system"])


@router.get("/api/health", response_model=HealthResponse)
async def health_check(request: Request) -> HealthResponse:
    """Return service health and capability status."""
    settings = get_settings()
    ml_loaded = bool(getattr(request.app.state, "ml_model_loaded", False))
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        ml_model_loaded=ml_loaded,
        safe_browsing_configured=bool(settings.google_safe_browsing_api_key.strip()),
        phishing_feeds_enabled=settings.enable_phishing_feeds,
        rdap_enabled=settings.enable_rdap_lookup,
    )
