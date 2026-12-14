"""PII & URL redaction utilities for opt-in feedback storage."""

import regex as re

# Order matters: URLs first, then emails, UPI IDs, phones, Aadhaar/PAN, long account numbers.
_URL_RE = re.compile(
    r"(?:hxxps?|https?|ftp)://[^\s<>\"']+|"
    r"\b(?:www\.)?[a-zA-Z0-9-]+(?:\[\.\]|\.)[a-zA-Z]{2,}(?:/[^\s<>\"']*)?",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_UPI_ID_RE = re.compile(
    r"\b[A-Za-z0-9._-]{2,}@(?:okaxis|okhdfcbank|okicici|oksbi|ybl|ibl|axl|paytm|upi|apl|pingpay)\b",
    re.IGNORECASE,
)
_INDIAN_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+91[\s\-]?|0)?[6-9]\d{4}[\s\-]?\d{5}(?!\d)",
)
_INTL_PHONE_RE = re.compile(
    r"\+\d{1,3}[\s\-]?\(?\d{2,4}\)?[\s\-]?\d{3,4}\s*[\s\-]?\d{3,5}",
)
_AADHAAR_RE = re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_CARD_OR_ACC_RE = re.compile(r"\b\d{9,18}\b")


def redact_sensitive_text(text: str, max_length: int = 2000) -> str:
    """Redact phone numbers, emails, UPI IDs, URLs, Aadhaar, PAN, and account numbers.

    Used strictly when a user explicitly opts into storing redacted feedback.
    """
    if not text:
        return ""

    cleaned = text[:max_length]
    cleaned = _UPI_ID_RE.sub("[UPI_ID]", cleaned, timeout=0.5)
    cleaned = _EMAIL_RE.sub("[EMAIL]", cleaned, timeout=0.5)
    cleaned = _URL_RE.sub("[URL]", cleaned, timeout=0.5)
    cleaned = _INDIAN_PHONE_RE.sub("[PHONE]", cleaned, timeout=0.5)
    cleaned = _INTL_PHONE_RE.sub("[PHONE]", cleaned, timeout=0.5)
    cleaned = _AADHAAR_RE.sub("[AADHAAR]", cleaned, timeout=0.5)
    cleaned = _PAN_RE.sub("[PAN]", cleaned, timeout=0.5)
    cleaned = _CARD_OR_ACC_RE.sub("[NUMBER]", cleaned, timeout=0.5)
    return cleaned.strip()
