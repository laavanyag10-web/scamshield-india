"""RDAP domain age lookup with caching and graceful degradation.

Queries public RDAP registries (rdap.org) only for the registrable domain,
never contacting the user-supplied URL host itself.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import httpx

from app.analysis.url_extract import ExtractedURL
from app.config import get_settings

RDAP_BASE_URL = "https://rdap.org/domain/"
_RESERVED_TEST_SUFFIXES = (".test", ".local", ".invalid", ".example", ".localhost")


@dataclass(frozen=True)
class DomainAgeResult:
    """Domain age lookup outcome."""

    age_days: int | None
    status: str  # "known" | "unknown" | "unavailable"


class RDAPCache:
    """In-memory TTL cache for RDAP domain age queries."""

    def __init__(self, ttl_hours: int = 12) -> None:
        self._ttl = timedelta(hours=ttl_hours)
        self._entries: dict[str, tuple[datetime, DomainAgeResult]] = {}

    def get(self, domain: str) -> DomainAgeResult | None:
        item = self._entries.get(domain)
        if not item:
            return None
        cached_at, result = item
        if datetime.now(UTC) - cached_at > self._ttl:
            del self._entries[domain]
            return None
        return result

    def set(self, domain: str, result: DomainAgeResult) -> None:
        self._entries[domain] = (datetime.now(UTC), result)


def _is_ip_or_reserved(domain: str) -> bool:
    if not domain:
        return True
    parts = domain.split(".")
    if len(parts) == 4 and all(p.isdigit() for p in parts):
        return True
    return domain.endswith(_RESERVED_TEST_SUFFIXES)


def _parse_registration_days(payload: dict[str, object]) -> int | None:
    events = payload.get("events")
    if not isinstance(events, list):
        return None
    for event in events:
        if not isinstance(event, dict):
            continue
        if str(event.get("eventAction", "")).lower() == "registration":
            date_str = event.get("eventDate")
            if not isinstance(date_str, str):
                continue
            try:
                normalized = date_str.replace("Z", "+00:00")
                reg_dt = datetime.fromisoformat(normalized)
                if reg_dt.tzinfo is None:
                    reg_dt = reg_dt.replace(tzinfo=UTC)
                age = (datetime.now(UTC) - reg_dt).days
                return max(0, age)
            except ValueError:
                return None
    return None


async def lookup_domain_age(
    url: ExtractedURL,
    cache: RDAPCache,
    client: httpx.AsyncClient,
) -> tuple[DomainAgeResult, str | None]:
    """Query RDAP for domain registration age, returning a skipped reason if unavailable."""
    settings = get_settings()
    if not settings.enable_rdap_lookup:
        return DomainAgeResult(age_days=None, status="unavailable"), "Domain age lookup (disabled)"

    domain = url.registrable_domain.lower()
    if _is_ip_or_reserved(domain):
        return DomainAgeResult(age_days=None, status="unknown"), None

    cached = cache.get(domain)
    if cached is not None:
        return cached, None

    try:
        resp = await client.get(
            f"{RDAP_BASE_URL}{domain}",
            timeout=settings.rdap_timeout_seconds,
            headers={"Accept": "application/rdap+json, application/json"},
        )
        if resp.status_code == 404:
            res = DomainAgeResult(age_days=None, status="unknown")
            cache.set(domain, res)
            return res, None
        if resp.status_code >= 400:
            return (
                DomainAgeResult(age_days=None, status="unavailable"),
                f"Domain age RDAP (HTTP {resp.status_code})",
            )

        data = resp.json()
        days = _parse_registration_days(data)
        if days is None:
            res = DomainAgeResult(age_days=None, status="unknown")
        else:
            res = DomainAgeResult(age_days=days, status="known")
        cache.set(domain, res)
        return res, None
    except (httpx.HTTPError, TimeoutError, ValueError):
        return (
            DomainAgeResult(age_days=None, status="unavailable"),
            "Domain age RDAP (timeout or network error)",
        )
