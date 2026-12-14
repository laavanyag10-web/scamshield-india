"""POST /api/check endpoint for analyzing suspicious messages or links."""

from fastapi import APIRouter, Request, Response

from app.analysis.domain_age import RDAPCache
from app.analysis.ml_classifier import ScamMLClassifier
from app.analysis.pipeline import AnalysisRuntime, run_analysis_pipeline
from app.analysis.reputation import PhishingFeedCache
from app.config import get_settings
from app.core.rate_limit import limiter
from app.db.database import increment_check_stats
from app.schemas.check import CheckRequest, CheckResponse

router = APIRouter(tags=["analysis"])


def _check_rate_limit() -> str:
    return get_settings().rate_limit_checks


def _get_runtime(request: Request) -> AnalysisRuntime:
    runtime = getattr(request.app.state, "analysis_runtime", None)
    if isinstance(runtime, AnalysisRuntime):
        return runtime
    # Fallback for isolated tests using TestClient without lifespan
    return AnalysisRuntime(
        feed_cache=PhishingFeedCache(),
        rdap_cache=RDAPCache(),
        ml_classifier=ScamMLClassifier(model=None),
    )


@router.post("/api/check", response_model=CheckResponse)
@limiter.limit(_check_rate_limit)
async def check_message(
    request: Request, response: Response, payload: CheckRequest
) -> CheckResponse:
    """Analyze a suspicious SMS, WhatsApp message, email, or link in memory."""
    runtime = _get_runtime(request)
    result, categories = await run_analysis_pipeline(
        text=payload.text,
        url=payload.url,
        runtime=runtime,
    )
    await increment_check_stats(result.verdict, categories)
    return result
