"""Brand lookalike and impersonation detection using brands.yaml and edit distance."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from rapidfuzz.distance import Levenshtein

from app.analysis.url_extract import ExtractedURL

BRANDS_FILE = Path(__file__).resolve().parent / "brands.yaml"

# Common visual substitutions in phishing domains
_DOMAIN_CONFUSABLES = str.maketrans(
    {
        "0": "o",
        "1": "l",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
        "@": "a",
        "$": "s",
    }
)


@dataclass(frozen=True)
class BrandEntry:
    """Protected brand definition."""

    id: str
    name: str
    keywords: tuple[str, ...]
    official_domains: tuple[str, ...]


@dataclass(frozen=True)
class LookalikeResult:
    """Outcome of checking a URL against protected brands."""

    is_official_brand_domain: bool
    lookalike_of: str | None
    reasons: list[str]
    score_contribution: int


@lru_cache
def load_brands(path: Path = BRANDS_FILE) -> tuple[BrandEntry, ...]:
    """Load protected brands and their official domains from YAML."""
    with path.open("r", encoding="utf-8") as fh:
        data: dict[str, Any] = yaml.safe_load(fh) or {}

    brands: list[BrandEntry] = []
    for entry in data.get("brands", []):
        brands.append(
            BrandEntry(
                id=str(entry["id"]),
                name=str(entry["name"]),
                keywords=tuple(str(k).lower() for k in entry.get("keywords", [])),
                official_domains=tuple(str(d).lower() for d in entry.get("official_domains", [])),
            )
        )
    return tuple(brands)


def _normalize_domain_label(label: str) -> str:
    """Normalize visual tricks inside a domain label (rn->m, vv->w, 0->o, 1->l)."""
    cleaned = label.lower().translate(_DOMAIN_CONFUSABLES)
    cleaned = cleaned.replace("rn", "m").replace("vv", "w")
    return cleaned


def _matches_official_domain(url: ExtractedURL, official_domains: tuple[str, ...]) -> bool:
    """Return True if host is an exact official domain or a subdomain of one."""
    host = url.host.lower()
    for official in official_domains:
        if host == official or host.endswith(f".{official}"):
            return True
    return False


def detect_lookalike(
    url: ExtractedURL, brands: tuple[BrandEntry, ...] | None = None
) -> LookalikeResult:
    """Analyze whether a URL impersonates or typosquats a protected brand."""
    active_brands = brands if brands is not None else load_brands()

    # 1. Exact official domain check first
    for brand in active_brands:
        if _matches_official_domain(url, brand.official_domains):
            return LookalikeResult(
                is_official_brand_domain=True,
                lookalike_of=None,
                reasons=[],
                score_contribution=0,
            )

    reasons: list[str] = []
    matched_brand: str | None = None
    score = 0

    host = url.host.lower()
    reg_label = url.domain.lower()
    norm_reg_label = _normalize_domain_label(reg_label)
    norm_path = _normalize_domain_label(url.path)

    # 2. Punycode / IDN homograph check
    if "xn--" in host or any(ord(ch) > 127 for ch in host):
        reasons.append("Uses internationalized/punycode characters (possible homograph domain)")
        score += 22

    # 3. Check each protected brand
    for brand in active_brands:
        # 3a. Official domain embedded as subdomain of an unrelated registrable domain
        # e.g. sbi.co.in.verify-login.test
        for official in brand.official_domains:
            if url.subdomain and official in url.subdomain:
                matched_brand = brand.name
                reasons.append(
                    f"Places '{official}' inside a subdomain of unrelated domain '{url.registrable_domain}'"
                )
                score += 35
                break

        if matched_brand:
            break

        # 3b. Brand keyword embedded in unrelated domain or subdomain
        for kw in brand.keywords:
            if len(kw) < 3:
                continue
            if kw in norm_reg_label or (url.subdomain and kw in _normalize_domain_label(url.subdomain)):
                matched_brand = brand.name
                reasons.append(
                    f"Uses '{brand.name}' brand name inside unrelated domain '{url.registrable_domain}'"
                )
                score += 28
                break
            if kw in norm_path and len(kw) >= 4:
                matched_brand = brand.name
                reasons.append(
                    f"Uses '{brand.name}' brand keyword in the URL path of '{url.registrable_domain}'"
                )
                score += 18
                break

        if matched_brand:
            break

        # 3c. Edit-distance typosquatting against brand keywords / official domain labels
        # Split hyphenated domain tokens so 'amaz0n-support' checks 'amaz0n' -> 'amazon'
        tokens = [t for t in reg_label.replace("-", " ").split() if len(t) >= 4]
        norm_tokens = [_normalize_domain_label(t) for t in tokens]

        targets: set[str] = set()
        for kw in brand.keywords:
            if len(kw) >= 4:
                targets.add(kw)
        for official in brand.official_domains:
            official_label = official.split(".", 1)[0]
            if len(official_label) >= 4:
                targets.add(official_label)

        for target in targets:
            max_dist = 1 if len(target) <= 5 else 2
            for raw_tok, norm_tok in zip(tokens, norm_tokens, strict=True):
                if abs(len(norm_tok) - len(target)) > max_dist:
                    continue
                dist_norm = Levenshtein.distance(norm_tok, target)
                dist_raw = Levenshtein.distance(raw_tok, target)
                if dist_norm == 0 or (0 < dist_norm <= max_dist) or (0 < dist_raw <= max_dist):
                    matched_brand = brand.name
                    reasons.append(
                        f"Lookalike domain '{url.registrable_domain}' closely mimics '{brand.name}'"
                    )
                    score += 32
                    break
            if matched_brand:
                break

        if matched_brand:
            break

    # Deduplicate reasons preserving order
    unique_reasons = list(dict.fromkeys(reasons))
    return LookalikeResult(
        is_official_brand_domain=False,
        lookalike_of=matched_brand,
        reasons=unique_reasons,
        score_contribution=min(score, 45),
    )
