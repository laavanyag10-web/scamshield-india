"""Reputation lookups: Google Safe Browsing v4 + locally cached phishing feeds.

Never fetches user-supplied URLs directly and never sends user URLs to unofficial third parties.
"""

import hashlib
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

import httpx

from app.analysis.url_extract import ExtractedURL
from app.config import get_settings

logger = logging.getLogger(__name__)

SAFE_BROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
OPENPHISH_FEED_URL = "https://openphish.com/feed.txt"
URLHAUS_FEED_URL = "https://urlhaus.abuse.ch/downloads/text_online/"


@dataclass(frozen=True)
class ReputationOutcome:
    """Reputation lookup result for a single URL."""

    status: str  # "clean" | "flagged" | "unavailable"
    source: str | None = None
    detail: str | None = None


class PhishingFeedCache:
    """In-memory cache of public phishing URLs and hostnames from OpenPhish / URLhaus."""

    def __init__(self) -> None:
        self.url_hashes: set[str] = set()
        self.flagged_domains: set[str] = set()
        self.last_refresh: datetime | None = None
        self.last_error: str | None = None

    @staticmethod
    def _hash_url(url: str) -> str:
        return hashlib.sha256(url.strip().rstrip("/").lower().encode("utf-8")).hexdigest()

    def is_stale(self, refresh_hours: int) -> bool:
        if self.last_refresh is None:
            return True
        return datetime.now(UTC) - self.last_refresh > timedelta(hours=refresh_hours)

    def populate_from_lines(self, lines: list[str]) -> None:
        new_hashes: set[str] = set()
        new_domains: set[str] = set()
        for raw_line in lines:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if not line.startswith(("http://", "https://")):
                continue
            new_hashes.add(self._hash_url(line))
            host = (urlparse(line).hostname or "").lower()
            if host:
                new_domains.add(host)
        self.url_hashes = new_hashes
        self.flagged_domains = new_domains
        self.last_refresh = datetime.now(UTC)
        self.last_error = None

    def check(self, url: ExtractedURL) -> tuple[bool, str | None]:
        """Check URL hash and exact hostname against cached phishing feeds."""
        if not self.url_hashes and not self.flagged_domains:
            return (False, None)
        if self._hash_url(url.normalized_url) in self.url_hashes:
            return (True, "Phishing feed (exact URL match)")
        if url.host in self.flagged_domains:
            return (True, "Phishing feed (known malicious host)")
        return (False, None)

    async def refresh_if_needed(self, client: httpx.AsyncClient, refresh_hours: int) -> bool:
        """Download public community phishing feeds if cache is stale. Returns availability."""
        if not self.is_stale(refresh_hours):
            return bool(self.url_hashes or self.flagged_domains)

        collected_lines: list[str] = []
        any_success = False
        for feed_url in (OPENPHISH_FEED_URL, URLHAUS_FEED_URL):
            try:
                resp = await client.get(feed_url, timeout=5.0)
                if resp.status_code == 200 and resp.text:
                    collected_lines.extend(resp.text.splitlines()[:25_000])
                    any_success = True
            except (httpx.HTTPError, TimeoutError) as exc:
                logger.warning("Phishing feed refresh failed for a feed source: %s", type(exc).__name__)

        if any_success:
            self.populate_from_lines(collected_lines)
            return True

        self.last_error = "unavailable"
        return bool(self.url_hashes or self.flagged_domains)


async def _check_safe_browsing(
    urls: list[ExtractedURL],
    api_key: str,
    client: httpx.AsyncClient,
) -> tuple[dict[str, ReputationOutcome], str | None]:
    """Query Google Safe Browsing v4 Lookup API in a single batch request."""
    if not urls:
        return {}, None
    if not api_key.strip():
        return {}, "Google Safe Browsing (API key not configured)"

    payload = {
        "client": {"clientId": "scamshield-india", "clientVersion": "1.0.0"},
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": u.normalized_url} for u in urls],
        },
    }

    try:
        resp = await client.post(
            SAFE_BROWSING_ENDPOINT,
            params={"key": api_key.strip()},
            json=payload,
            timeout=5.0,
        )
        if resp.status_code == 429:
            return {}, "Google Safe Browsing (quota exceeded)"
        if resp.status_code >= 400:
            return {}, f"Google Safe Browsing (HTTP {resp.status_code})"

        data = resp.json()
        matches = data.get("matches", [])
        flagged_map: dict[str, str] = {}
        for match in matches:
            threat_url = match.get("threat", {}).get("url")
            threat_type = match.get("threatType", "SOCIAL_ENGINEERING")
            if threat_url:
                flagged_map[threat_url] = threat_type

        outcomes: dict[str, ReputationOutcome] = {}
        for u in urls:
            if u.normalized_url in flagged_map:
                outcomes[u.normalized_url] = ReputationOutcome(
                    status="flagged",
                    source="Google Safe Browsing",
                    detail=f"Flagged as {flagged_map[u.normalized_url]}",
                )
            else:
                outcomes[u.normalized_url] = ReputationOutcome(
                    status="clean",
                    source="Google Safe Browsing",
                )
        return outcomes, None
    except (httpx.HTTPError, TimeoutError, ValueError):
        return {}, "Google Safe Browsing (network error or timeout)"


async def check_urls_reputation(
    urls: list[ExtractedURL],
    feed_cache: PhishingFeedCache,
    client: httpx.AsyncClient,
) -> tuple[dict[str, ReputationOutcome], list[str]]:
    """Run Safe Browsing + local phishing feed checks with graceful degradation."""
    if not urls:
        return {}, []

    settings = get_settings()
    skipped: list[str] = []
    outcomes: dict[str, ReputationOutcome] = {}

    # 1. Local phishing feeds
    feeds_available = False
    if settings.enable_phishing_feeds:
        feeds_available = await feed_cache.refresh_if_needed(
            client, settings.phishing_feed_refresh_hours
        )
        if not feeds_available:
            skipped.append("Community phishing feeds (unavailable)")
    else:
        skipped.append("Community phishing feeds (disabled)")

    # 2. Google Safe Browsing
    gsb_outcomes, gsb_skip = await _check_safe_browsing(
        urls, settings.google_safe_browsing_api_key, client
    )
    if gsb_skip:
        skipped.append(gsb_skip)

    # Combine per-URL outcomes (flagged overrides clean; if neither succeeded -> unavailable)
    for u in urls:
        feed_hit, feed_source = (
            feed_cache.check(u) if feeds_available else (False, None)
        )
        if feed_hit:
            outcomes[u.normalized_url] = ReputationOutcome(
                status="flagged",
                source=feed_source or "Phishing feed",
                detail="Matched a known phishing URL or malicious host in public threat feeds",
            )
            continue

        gsb_res = gsb_outcomes.get(u.normalized_url)
        if gsb_res is not None:
            outcomes[u.normalized_url] = gsb_res
        elif feeds_available:
            outcomes[u.normalized_url] = ReputationOutcome(
                status="clean",
                source="Phishing feeds",
            )
        else:
            outcomes[u.normalized_url] = ReputationOutcome(
                status="unavailable",
                source=None,
            )

    return outcomes, skipped
