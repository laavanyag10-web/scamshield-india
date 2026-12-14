"""API, scoring override, privacy, and no-outbound-fetch tests."""

import logging
import sqlite3
from pathlib import Path

import pytest
import respx
from fastapi.testclient import TestClient

from app.config import get_settings
from app.core.rate_limit import limiter
from app.main import create_app


@pytest.fixture
def isolated_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_scamshield.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("GOOGLE_SAFE_BROWSING_API_KEY", "")
    monkeypatch.setenv("ENABLE_PHISHING_FEEDS", "false")
    monkeypatch.setenv("ENABLE_RDAP_LOOKUP", "false")
    monkeypatch.setenv("ML_MODEL_PATH", str(tmp_path / "nonexistent_model.joblib"))
    get_settings.cache_clear()
    limiter.reset()
    app = create_app()
    yield app, db_file
    get_settings.cache_clear()


def test_fake_kyc_lookalike_returns_likely_scam_and_never_contacts_host(
    isolated_app, caplog: pytest.LogCaptureFixture
) -> None:
    app, db_file = isolated_app
    unique_secret_phrase = "SECRET_USER_NAME_RAMESH_9811223344"
    message = (
        f"Dear {unique_secret_phrase}, your SBI KYC is pending! "
        "Your account will be blocked within 24 hours. "
        "Update immediately at https://sbi-kyc-update.xyz/verify"
    )

    caplog.set_level(logging.DEBUG)

    # Assert NO outbound HTTP calls are made at all (feeds & RDAP disabled, host never contacted)
    with respx.mock(assert_all_mocked=True):
        with TestClient(app) as client:
            resp = client.post("/api/check", json={"text": message})

    assert resp.status_code == 200
    data = resp.json()
    assert data["verdict"] == "likely_scam"
    assert data["verdict_label"] == "Likely scam"
    assert data["score"] >= 65
    assert len(data["highlights"]) >= 2
    assert len(data["reasons"]) >= 2
    assert len(data["links"]) == 1
    assert data["links"][0]["display_url"] == "hxxps://sbi-kyc-update[.]xyz/verify"
    assert data["links"][0]["lookalike_of"] == "State Bank of India (SBI)"
    assert "1930" in data["disclaimer"]
    assert len(data["skipped_checks"]) >= 1

    # Ensure internal weights/regexes are never leaked
    for reason in data["reasons"]:
        assert "weight" not in reason
        assert "patterns" not in reason

    # Ensure submitted message text NEVER appears in logs
    assert unique_secret_phrase not in caplog.text
    assert "sbi-kyc-update.xyz" not in caplog.text

    # Ensure submitted message text NEVER appears in SQLite DB
    conn = sqlite3.connect(db_file)
    try:
        rows = conn.execute("SELECT key, count FROM aggregate_stats").fetchall()
        keys = dict(rows)
        assert keys["total_checks"] == 1
        assert keys["verdict_likely_scam"] == 1
        fb_rows = conn.execute("SELECT * FROM opt_in_feedback").fetchall()
        assert fb_rows == []
    finally:
        conn.close()


def test_genuine_bank_otp_returns_safe_verdict(isolated_app) -> None:
    app, _ = isolated_app
    msg = (
        "OTP for purchase of Rs 799 on HDFC Bank Card XX4321 is 482910. "
        "Valid for 5 minutes. Never share this OTP with anyone."
    )
    with TestClient(app) as client:
        resp = client.post("/api/check", json={"text": msg})

    assert resp.status_code == 200
    data = resp.json()
    assert data["verdict"] == "safe"
    assert data["verdict_label"] == "Looks safe, stay careful"
    assert data["score"] < 30
    assert data["links"] == []


def test_opt_in_feedback_redacts_before_storing(isolated_app) -> None:
    app, db_file = isolated_app
    with TestClient(app) as client:
        resp = client.post(
            "/api/feedback",
            json={
                "verdict_was_correct": True,
                "user_label": "scam",
                "predicted_verdict": "likely_scam",
                "consent_to_store_redacted": True,
                "redacted_text": "Call +919876543210 or visit https://fake-bank.test/kyc",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["stored_redacted_text"] is True

        stats_resp = client.get("/api/stats")
        assert stats_resp.status_code == 200
        assert "total_checks" in stats_resp.json()

    conn = sqlite3.connect(db_file)
    try:
        row = conn.execute("SELECT redacted_text FROM opt_in_feedback").fetchone()
        assert row is not None
        assert "9876543210" not in row[0]
        assert "fake-bank.test" not in row[0]
        assert "[PHONE]" in row[0]
        assert "[URL]" in row[0]
    finally:
        conn.close()


def test_check_validation_and_health_endpoint(isolated_app) -> None:
    app, _ = isolated_app
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assert health.json()["ml_model_loaded"] is False

        empty = client.post("/api/check", json={"text": "   "})
        assert empty.status_code == 422

        url_only = client.post("/api/check", json={"url": "https://amaz0n-support.test/login"})
        assert url_only.status_code == 200
        assert url_only.json()["verdict"] in {"suspicious", "likely_scam"}


def test_spa_static_serving_when_static_dir_configured(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    static_dir = tmp_path / "static"
    assets_dir = static_dir / "assets"
    assets_dir.mkdir(parents=True)
    (static_dir / "index.html").write_text("<html><body>ScamShield UI</body></html>", encoding="utf-8")
    (assets_dir / "app.js").write_text("console.log('ok');", encoding="utf-8")

    db_file = tmp_path / "spa.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("STATIC_DIR", str(static_dir))
    monkeypatch.setenv("ENABLE_PHISHING_FEEDS", "false")
    monkeypatch.setenv("ENABLE_RDAP_LOOKUP", "false")
    get_settings.cache_clear()
    try:
        app = create_app()
        with TestClient(app) as client:
            root_resp = client.get("/")
            assert root_resp.status_code == 200
            assert "ScamShield UI" in root_resp.text

            asset_resp = client.get("/assets/app.js")
            assert asset_resp.status_code == 200
            assert "console.log" in asset_resp.text

            api_404 = client.get("/api/does-not-exist")
            assert api_404.status_code == 404
    finally:
        get_settings.cache_clear()


def test_rate_limit_returns_friendly_429(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    db_file = tmp_path / "rl.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{db_file.as_posix()}")
    monkeypatch.setenv("ENABLE_PHISHING_FEEDS", "false")
    monkeypatch.setenv("ENABLE_RDAP_LOOKUP", "false")
    monkeypatch.setenv("RATE_LIMIT_CHECKS", "2/hour")
    get_settings.cache_clear()
    limiter.reset()

    app = create_app()
    try:
        with TestClient(app) as client:
            for _ in range(5):
                r = client.post("/api/check", json={"text": "hello world"})
                if r.status_code == 429:
                    assert "hourly check limit" in r.json()["detail"]
                    return
        pytest.fail("Expected 429 rate limit response within 5 requests")
    finally:
        limiter.reset()
        get_settings.cache_clear()
