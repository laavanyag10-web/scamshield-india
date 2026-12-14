"""Structural URL risk analysis (shorteners, IP hosts, TLDs, subdomains, length, obfuscation)."""

from dataclasses import dataclass

from app.analysis.lookalike import LookalikeResult, detect_lookalike
from app.analysis.url_extract import ExtractedURL

URL_SHORTENERS = frozenset(
    {
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "goo.gl",
        "ow.ly",
        "is.gd",
        "buff.ly",
        "cutt.ly",
        "rb.gy",
        "shorturl.at",
        "rebrand.ly",
        "tiny.cc",
        "v.gd",
        "s.id",
        "short.io",
        "t.ly",
        "bit.do",
        "cli.re",
    }
)

# Low-weight risky TLDs frequently abused for disposable phishing sites
SUSPICIOUS_TLDS = frozenset(
    {
        "xyz",
        "top",
        "click",
        "live",
        "icu",
        "tk",
        "ml",
        "ga",
        "cf",
        "gq",
        "buzz",
        "rest",
        "work",
        "monster",
        "cfd",
        "sbs",
        "shop",
        "vip",
        "online",
        "site",
    }
)


@dataclass(frozen=True)
class StructuralURLResult:
    """Structural & lookalike findings for a single URL."""

    url: ExtractedURL
    signals: list[str]
    lookalike: LookalikeResult
    score_contribution: int


def _is_ip_host(host: str) -> bool:
    parts = host.split(".")
    return len(parts) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)


def analyze_url_structure(url: ExtractedURL, message_mentions_bank_or_govt: bool = False) -> StructuralURLResult:
    """Inspect URL structure and brand lookalike properties without making network calls."""
    signals: list[str] = []
    score = 0

    if url.was_obfuscated:
        signals.append("Link was obfuscated (e.g. hxxp or [.] notation)")
        score += 10

    if url.registrable_domain in URL_SHORTENERS:
        signals.append(f"Uses a URL shortener ({url.registrable_domain}) that hides the true destination")
        score += 18

    if _is_ip_host(url.host):
        signals.append("Uses a raw IP address instead of a domain name")
        score += 24

    if url.has_at_symbol:
        signals.append("Contains '@' in the URL authority (can disguise the real destination host)")
        score += 25

    if url.subdomain and len(url.subdomain.split(".")) >= 3:
        signals.append("Has excessive nested subdomains")
        score += 12

    if url.domain.count("-") >= 3:
        signals.append("Domain contains many hyphens, common in disposable scam sites")
        score += 10

    if len(url.normalized_url) >= 90:
        signals.append("Unusually long URL")
        score += 6

    if url.suffix in SUSPICIOUS_TLDS:
        signals.append(f"Uses a high-abuse top-level domain (.{url.suffix})")
        score += 8

    if url.scheme == "http" and message_mentions_bank_or_govt:
        signals.append("Uses unencrypted HTTP instead of HTTPS while claiming to be a bank/official notice")
        score += 12

    lookalike = detect_lookalike(url)
    for reason in lookalike.reasons:
        signals.append(reason)
    score += lookalike.score_contribution

    return StructuralURLResult(
        url=url,
        signals=signals,
        lookalike=lookalike,
        score_contribution=min(score, 60),
    )
