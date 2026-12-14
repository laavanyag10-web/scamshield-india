"""Pydantic schemas for /api/check, /api/feedback, and /api/stats."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

VerdictType = Literal["safe", "suspicious", "likely_scam"]
ConfidenceType = Literal["low", "medium", "high"]
SeverityType = Literal["low", "medium", "high", "critical", "positive"]


class CheckRequest(BaseModel):
    """Input payload containing either a message text or a single URL."""

    text: str | None = Field(default=None, max_length=5000)
    url: str | None = Field(default=None, max_length=2048)

    @model_validator(mode="after")
    def validate_either_text_or_url(self) -> "CheckRequest":
        text_val = (self.text or "").strip()
        url_val = (self.url or "").strip()
        if not text_val and not url_val:
            raise ValueError("Please paste a message or a link to check.")
        return self


class ReasonItem(BaseModel):
    """Plain-language explanation for a detected signal."""

    id: str
    category: str
    title: str
    explanation: str
    severity: SeverityType


class HighlightSpan(BaseModel):
    """Character span in the original submitted text to highlight."""

    start: int = Field(ge=0)
    end: int = Field(gt=0)
    rule_id: str
    title: str
    explanation: str
    severity: SeverityType


class LinkAnalysisResult(BaseModel):
    """Analysis result for a single extracted URL, always displayed defanged."""

    display_url: str
    registrable_domain: str
    signals: list[str]
    reputation: Literal["clean", "flagged", "unavailable"]
    reputation_source: str | None = None
    domain_age_days: int | None = None
    domain_age_status: Literal["known", "unknown", "unavailable"] = "unknown"
    lookalike_of: str | None = None
    is_official_brand_domain: bool = False


class CheckResponse(BaseModel):
    """Complete analysis output returned by POST /api/check."""

    verdict: VerdictType
    verdict_label: str
    score: int = Field(ge=0, le=100)
    confidence: ConfidenceType
    reasons: list[ReasonItem]
    highlights: list[HighlightSpan]
    links: list[LinkAnalysisResult]
    advice: list[str]
    skipped_checks: list[str]
    ml_probability: float | None = Field(default=None, ge=0.0, le=1.0)
    disclaimer: str
