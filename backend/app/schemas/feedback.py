"""Pydantic schemas for feedback and aggregate stats."""

from typing import Literal

from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    """Opt-in user feedback payload."""

    verdict_was_correct: bool
    user_label: Literal["scam", "legit", "unsure"]
    predicted_verdict: Literal["safe", "suspicious", "likely_scam"] = "suspicious"
    consent_to_store_redacted: bool = False
    redacted_text: str | None = Field(default=None, max_length=5000)


class FeedbackResponse(BaseModel):
    """Acknowledgement for feedback submission."""

    status: str
    stored_redacted_text: bool


class StatsResponse(BaseModel):
    """Anonymous aggregate usage metrics."""

    total_checks: int
    verdict_distribution: dict[str, int]
    top_categories: dict[str, int]


class HealthResponse(BaseModel):
    """Service health response."""

    status: str
    version: str
    ml_model_loaded: bool
    safe_browsing_configured: bool
    phishing_feeds_enabled: bool
    rdap_enabled: bool
