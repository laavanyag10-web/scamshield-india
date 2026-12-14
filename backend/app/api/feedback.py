"""Opt-in feedback endpoint with mandatory PII/URL redaction."""

from fastapi import APIRouter, Request, Response

from app.config import get_settings
from app.core.rate_limit import limiter
from app.core.redaction import redact_sensitive_text
from app.db.database import save_opt_in_feedback
from app.schemas.feedback import FeedbackRequest, FeedbackResponse

router = APIRouter(tags=["feedback"])


def _feedback_rate_limit() -> str:
    return get_settings().rate_limit_feedback


@router.post("/api/feedback", response_model=FeedbackResponse)
@limiter.limit(_feedback_rate_limit)
async def submit_feedback(
    request: Request, response: Response, payload: FeedbackRequest
) -> FeedbackResponse:
    """Record user feedback; store message text only if user opted in, after redaction."""
    redacted: str | None = None
    stored_text = False

    if payload.consent_to_store_redacted and payload.redacted_text:
        redacted = redact_sensitive_text(payload.redacted_text)
        stored_text = bool(redacted)

    await save_opt_in_feedback(
        verdict_was_correct=payload.verdict_was_correct,
        user_label=payload.user_label,
        predicted_verdict=payload.predicted_verdict,
        redacted_text=redacted,
    )
    return FeedbackResponse(status="recorded", stored_redacted_text=stored_text)
