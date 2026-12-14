"""FastAPI application entrypoint for ScamShield India."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi.errors import RateLimitExceeded
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.analysis.domain_age import RDAPCache
from app.analysis.ml_classifier import ScamMLClassifier
from app.analysis.pipeline import AnalysisRuntime
from app.analysis.reputation import PhishingFeedCache
from app.api.check import router as check_router
from app.api.feedback import router as feedback_router
from app.api.health import router as health_router
from app.api.stats import router as stats_router
from app.config import get_settings
from app.core.logging_config import configure_logging
from app.core.rate_limit import limiter, rate_limit_exceeded_handler
from app.db.database import init_db


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add defensive security headers and enforce max request body size."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        settings = get_settings()
        if request.method in {"POST", "PUT", "PATCH"}:
            content_length = request.headers.get("content-length")
            if content_length:
                try:
                    if int(content_length) > settings.max_body_bytes:
                        return JSONResponse(
                            status_code=413,
                            content={"detail": "Request payload is too large."},
                        )
                except ValueError:
                    return JSONResponse(
                        status_code=400,
                        content={"detail": "Invalid Content-Length header."},
                    )

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize DB, caches, and optional ML classifier on startup."""
    settings = get_settings()
    configure_logging(debug=settings.debug)
    await init_db()

    ml_classifier = ScamMLClassifier.load_from_path(settings.ml_model_path)
    app.state.analysis_runtime = AnalysisRuntime(
        feed_cache=PhishingFeedCache(),
        rdap_cache=RDAPCache(),
        ml_classifier=ml_classifier,
    )
    app.state.ml_model_loaded = ml_classifier.is_loaded
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Explainable scam message & link checker tuned for common Indian fraud patterns. "
            "Processes messages in memory without storing them and never visits user links."
        ),
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)  # type: ignore[arg-type]

    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    app.include_router(health_router)
    app.include_router(check_router)
    app.include_router(stats_router)
    app.include_router(feedback_router)

    if settings.static_dir:
        static_root = Path(settings.static_dir).resolve()
        index_html = static_root / "index.html"
        assets_dir = static_root / "assets"
        if index_html.is_file():
            if assets_dir.is_dir():
                app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

            @app.get("/{full_path:path}", include_in_schema=False)
            async def serve_spa(full_path: str) -> FileResponse:
                if full_path.startswith(("api/", "docs", "openapi.json", "redoc")):
                    raise HTTPException(status_code=404, detail="Not found")
                candidate = (static_root / full_path).resolve()
                if full_path and candidate.is_relative_to(static_root) and candidate.is_file():
                    return FileResponse(candidate)
                return FileResponse(index_html)

    return app


app = create_app()
