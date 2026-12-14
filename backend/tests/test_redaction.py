"""Unit tests for PII/URL redaction and privacy log filtering."""

import logging

from app.core.logging_config import PrivacyLogFilter
from app.core.redaction import redact_sensitive_text


def test_redact_sensitive_text_masks_phone_upi_url_email_aadhaar_pan() -> None:
    sample = (
        "Call +91 98765 43210 or 9811122233 immediately. Pay to scammer@okicici "
        "via https://example-bank-kyc.test/login or hxxp://fake[.]test/pay. "
        "Email help@example.test, Aadhaar 1234 5678 9012, PAN ABCDE1234F, "
        "Acc 123456789012."
    )
    redacted = redact_sensitive_text(sample)

    assert "98765" not in redacted
    assert "9811122233" not in redacted
    assert "scammer@okicici" not in redacted
    assert "example-bank-kyc.test" not in redacted
    assert "fake[.]test" not in redacted
    assert "help@example.test" not in redacted
    assert "1234 5678 9012" not in redacted
    assert "ABCDE1234F" not in redacted
    assert "123456789012" not in redacted
    assert "[URL]" in redacted
    assert "[UPI_ID]" in redacted
    assert "[PHONE]" in redacted
    assert "[EMAIL]" in redacted
    assert "[AADHAAR]" in redacted
    assert "[PAN]" in redacted


def test_privacy_log_filter_scrubs_sensitive_values() -> None:
    log_filter = PrivacyLogFilter()
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="User checked https://phish.test/abc phone +919876543210 email a@b.test",
        args=(),
        exc_info=None,
    )
    assert log_filter.filter(record) is True
    assert "phish.test" not in record.msg
    assert "9876543210" not in record.msg
    assert "a@b.test" not in record.msg
