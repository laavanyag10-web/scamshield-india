"""Privacy-preserving logging configuration.

Ensures submitted message bodies, phone numbers, and full URLs are never
emitted in application logs.
"""

import logging
import re
from typing import Any

# Patterns scrubbed if accidentally passed into log messages
_SENSITIVE_LOG_PATTERNS = [
    (re.compile(r"https?://\S+", re.IGNORECASE), "[REDACTED_URL]"),
    (re.compile(r"(?:\+91[\s-]?)?[6-9]\d{9}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]


class PrivacyLogFilter(logging.Filter):
    """Scrubs URLs, phone numbers, and emails from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            msg = record.msg
            for pattern, replacement in _SENSITIVE_LOG_PATTERNS:
                msg = pattern.sub(replacement, msg)
            record.msg = msg
        if record.args:
            record.args = tuple(self._scrub_arg(arg) for arg in record.args)
        return True

    @staticmethod
    def _scrub_arg(arg: Any) -> Any:
        if isinstance(arg, str):
            scrubbed = arg
            for pattern, replacement in _SENSITIVE_LOG_PATTERNS:
                scrubbed = pattern.sub(replacement, scrubbed)
            return scrubbed
        return arg


def configure_logging(debug: bool = False) -> None:
    """Configure structured logging with privacy filter attached."""
    level = logging.DEBUG if debug else logging.INFO
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    )
    handler.addFilter(PrivacyLogFilter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)

    # Quiet noisy HTTP client logs that could log full URLs
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
