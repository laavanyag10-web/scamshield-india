"""Adversarial input, ReDoS, XSS safety, and boundary tests."""

import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.analysis.rules import evaluate_rules
from app.analysis.url_extract import extract_urls
from app.config import get_settings
from app.core.rate_limit import limiter
from app.core.text_normalize import normalize_text
from app.main import create_app


def test_adversarial_redos_and_unicode_complete_quickly() -> None:
    adversarial_inputs = [
        "a/c " + "x " * 1800 + "blocked!",
        "share " + "a" * 3000 + " otp",
        "https://" + "sub." * 400 + "example.test/path",
        "\u200b\u200c\u200d" * 500 + "КYС аnd 0ТP",  # mixed Cyrillic + zero-width
        "🎉🔥💥" * 400 + " Congratulations you won!",
        "http://[" + "a" * 500 + "]",  # malformed IPv6-like token
    ]

    start = time.perf_counter()
    for payload in adversarial_inputs:
        norm = normalize_text(payload)
        evaluate_rules(norm)
        extract_urls(payload)
    elapsed = time.perf_counter() - start
    assert elapsed < 3.0, f"Adversarial inputs took too long: {elapsed:.2f}s"


def test_xss_payload_in_message_is_not_executed_and_headers_are_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "sec.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("ENABLE_PHISHING_FEEDS", "false")
    monkeypatch.setenv("ENABLE_RDAP_LOOKUP", "false")
    get_settings.cache_clear()
    limiter.reset()

    app = create_app()
    try:
        xss_text = "<script>alert('xss')</script> Your KYC is pending at https://evil-bank.test"
        with TestClient(app) as client:
            resp = client.post("/api/check", json={"text": xss_text})
            assert resp.status_code == 200
            assert resp.headers["x-content-type-options"] == "nosniff"
            assert resp.headers["x-frame-options"] == "DENY"
            assert resp.headers["referrer-policy"] == "strict-origin-when-cross-origin"

            # Too-long text (>5000 chars) rejected cleanly
            too_long = client.post("/api/check", json={"text": "x" * 5001})
            assert too_long.status_code == 422

            # Oversized HTTP body (>32KB) rejected with 413
            oversized = client.post(
                "/api/check",
                content=b'{"text":"' + b"a" * 40_000 + b'"}',
                headers={"Content-Type": "application/json"},
            )
            assert oversized.status_code == 413
    finally:
        limiter.reset()
        get_settings.cache_clear()
