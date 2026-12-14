"""Mocked tests for Google Safe Browsing, phishing feeds, and RDAP domain age."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest
import respx

from app.analysis.domain_age import RDAP_BASE_URL, RDAPCache, lookup_domain_age
from app.analysis.reputation import (
    OPENPHISH_FEED_URL,
    SAFE_BROWSING_ENDPOINT,
    URLHAUS_FEED_URL,
    PhishingFeedCache,
    check_urls_reputation,
)
from app.analysis.url_extract import extract_urls
from app.config import get_settings


@pytest.mark.asyncio
async def test_reputation_graceful_degradation_when_no_key_and_feeds_fail() -> None:
    urls = extract_urls("Visit https://unknown-site.org/login")
    cache = PhishingFeedCache()

    with respx.mock(assert_all_mocked=True) as mock_http:
        mock_http.get(OPENPHISH_FEED_URL).mock(return_value=httpx.Response(503))
        mock_http.get(URLHAUS_FEED_URL).mock(side_effect=httpx.ConnectTimeout("timeout"))

        async with httpx.AsyncClient() as client:
            outcomes, skipped = await check_urls_reputation(urls, cache, client)

    assert outcomes[urls[0].normalized_url].status == "unavailable"
    assert any("Safe Browsing" in s for s in skipped)
    assert any("phishing feeds" in s.lower() for s in skipped)


@pytest.mark.asyncio
async def test_reputation_safe_browsing_and_feed_hits(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GOOGLE_SAFE_BROWSING_API_KEY", "fake-test-key")
    get_settings.cache_clear()

    try:
        urls = extract_urls("https://phish-one.org/login and https://clean-site.org/home")
        cache = PhishingFeedCache()

        with respx.mock(assert_all_mocked=True) as mock_http:
            mock_http.get(OPENPHISH_FEED_URL).mock(
                return_value=httpx.Response(200, text="https://phish-one.org/login\n")
            )
            mock_http.get(URLHAUS_FEED_URL).mock(return_value=httpx.Response(200, text=""))
            mock_http.post(SAFE_BROWSING_ENDPOINT).mock(
                return_value=httpx.Response(
                    200,
                    json={
                        "matches": [
                            {
                                "threatType": "SOCIAL_ENGINEERING",
                                "threat": {"url": "https://phish-one.org/login"},
                            }
                        ]
                    },
                )
            )

            async with httpx.AsyncClient() as client:
                outcomes, skipped = await check_urls_reputation(urls, cache, client)

        assert skipped == []
        assert outcomes["https://phish-one.org/login"].status == "flagged"
        assert outcomes["https://clean-site.org/home"].status == "clean"
    finally:
        get_settings.cache_clear()


@pytest.mark.asyncio
async def test_safe_browsing_quota_exceeded_degrades_gracefully(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GOOGLE_SAFE_BROWSING_API_KEY", "fake-test-key")
    get_settings.cache_clear()
    try:
        urls = extract_urls("https://example.org/check")
        cache = PhishingFeedCache()
        cache.populate_from_lines(["https://other-phish.org/bad"])

        with respx.mock(assert_all_mocked=True) as mock_http:
            mock_http.post(SAFE_BROWSING_ENDPOINT).mock(return_value=httpx.Response(429))
            async with httpx.AsyncClient() as client:
                outcomes, skipped = await check_urls_reputation(urls, cache, client)

        assert any("quota exceeded" in s for s in skipped)
        assert outcomes["https://example.org/check"].status == "clean"
    finally:
        get_settings.cache_clear()


@pytest.mark.asyncio
async def test_rdap_domain_age_young_domain_and_timeout() -> None:
    recent_iso = (datetime.now(UTC) - timedelta(days=5)).isoformat()
    urls = extract_urls("https://brand-new-site.org/kyc and https://timeout-site.org/pay")
    cache = RDAPCache()

    with respx.mock(assert_all_mocked=True) as mock_http:
        mock_http.get(f"{RDAP_BASE_URL}brand-new-site.org").mock(
            return_value=httpx.Response(
                200,
                json={"events": [{"eventAction": "registration", "eventDate": recent_iso}]},
            )
        )
        mock_http.get(f"{RDAP_BASE_URL}timeout-site.org").mock(
            side_effect=httpx.ReadTimeout("timeout")
        )

        async with httpx.AsyncClient() as client:
            res1, skip1 = await lookup_domain_age(urls[0], cache, client)
            res2, skip2 = await lookup_domain_age(urls[1], cache, client)

    assert skip1 is None
    assert res1.status == "known"
    assert res1.age_days is not None and 4 <= res1.age_days <= 6

    assert skip2 is not None and "RDAP" in skip2
    assert res2.status == "unavailable"
