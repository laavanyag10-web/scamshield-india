"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings for ScamShield India backend."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ScamShield India"
    app_version: str = "1.0.0"
    app_env: Literal["development", "production", "test"] = "development"
    debug: bool = False

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    # SQLite only for anonymous counters & opt-in redacted feedback
    database_url: str = f"sqlite+aiosqlite:///{(BACKEND_ROOT / 'data' / 'scamshield.db').as_posix()}"

    # Input & rate limits
    max_text_length: int = 5000
    max_body_bytes: int = 32_768
    rate_limit_checks: str = "30/hour"
    rate_limit_feedback: str = "20/hour"

    # External reputation APIs (optional — graceful degradation when empty/unavailable)
    google_safe_browsing_api_key: str = Field(default="", repr=False)
    phishtank_app_key: str = Field(default="", repr=False)
    enable_phishing_feeds: bool = True
    phishing_feed_refresh_hours: int = 6

    # RDAP domain age lookup
    enable_rdap_lookup: bool = True
    rdap_timeout_seconds: float = 4.0

    # ML Classifier
    ml_model_path: str = str(BACKEND_ROOT / "ml" / "artifacts" / "scam_classifier.joblib")
    enable_ml_classifier: bool = True

    # Optional directory containing built frontend static files (used in single-container deploys)
    static_dir: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
