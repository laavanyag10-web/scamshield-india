"""URL extraction, de-obfuscation, and safe defanging without ever making network calls to URLs."""

from dataclasses import dataclass
from urllib.parse import urlparse

import regex as re
import tldextract

# Offline-only tldextract: never fetches PSL over the network
_EXTRACTOR = tldextract.TLDExtract(suffix_list_urls=())

# Match explicit scheme (including hxxp/hxxps) OR bare domain/IP with optional path
_CANDIDATE_URL_RE = re.compile(
    r"(?:(?:hxxps?|https?)://|www\.)[^\s<>\"']+|"
    r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?:/[^\s<>\"']*)?|"
    r"\b[a-zA-Z0-9-]+(?:\s*(?:\[\.\]|\(\.\)|\{\.\}|\.)\s*[a-zA-Z0-9-]+)+(?::\d{1,5})?(?:/[^\s<>\"']*)?",
    re.IGNORECASE,
)

_TRAILING_PUNCT = ".,;:!?)\"'`>]}*"


@dataclass(frozen=True)
class ExtractedURL:
    """Normalized URL metadata for downstream static & reputation checks."""

    raw: str
    normalized_url: str
    display_url: str
    scheme: str
    host: str
    subdomain: str
    domain: str
    suffix: str
    registrable_domain: str
    path: str
    was_obfuscated: bool
    has_at_symbol: bool


def deobfuscate_url_string(raw: str) -> tuple[str, bool]:
    """Convert hxxp, [.], (.), spaces around dots into standard URL syntax."""
    cleaned = raw.strip().rstrip(_TRAILING_PUNCT)
    changed = False

    if re.match(r"^hxxps?://", cleaned, re.IGNORECASE):
        cleaned = re.sub(r"^hxxp", "http", cleaned, count=1, flags=re.IGNORECASE)
        changed = True

    for pattern in (r"\s*\[\.\]\s*", r"\s*\(\.\)\s*", r"\s*\{\.\}\s*", r"\s+\.\s+"):
        updated = re.sub(pattern, ".", cleaned)
        if updated != cleaned:
            cleaned = updated
            changed = True

    return cleaned, changed


def defang_url(url: str) -> str:
    """Return a non-clickable defanged representation (hxxps://example[.]com/path)."""
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme == "https":
        defanged_scheme = "hxxps"
    elif scheme == "http":
        defanged_scheme = "hxxp"
    else:
        defanged_scheme = scheme or "hxxp"

    netloc = parsed.netloc.replace(".", "[.]")
    suffix = parsed.path or ""
    if parsed.query:
        suffix += f"?{parsed.query}"
    return f"{defanged_scheme}://{netloc}{suffix}"


def _is_ipv4(host: str) -> bool:
    parts = host.split(".")
    if len(parts) != 4:
        return False
    return all(p.isdigit() and 0 <= int(p) <= 255 for p in parts)


def extract_urls(text: str, max_urls: int = 15) -> list[ExtractedURL]:
    """Extract and normalize URLs from message text or standalone URL input."""
    if not text:
        return []

    results: list[ExtractedURL] = []
    seen_normalized: set[str] = set()

    try:
        matches = list(_CANDIDATE_URL_RE.finditer(text, timeout=0.5))
    except TimeoutError:
        return []

    for match in matches:
        raw_token = match.group(0)
        # Skip email addresses (local@domain) unless there is an explicit scheme
        start_idx = match.start()
        if start_idx > 0 and text[start_idx - 1] == "@" and "://" not in raw_token.lower():
            continue

        deobf, was_obfuscated = deobfuscate_url_string(raw_token)
        if not deobf:
            continue

        # Avoid matching ordinary decimal numbers or currency like Rs.500 or 2.5
        if "://" not in deobf and not deobf.lower().startswith("www."):
            host_part = deobf.split("/", 1)[0].split(":", 1)[0]
            if not _is_ipv4(host_part):
                ext_check = _EXTRACTOR(host_part)
                # Require a valid public suffix (or .test / .local / .invalid for test fixtures)
                if not ext_check.domain:
                    continue
                if not ext_check.suffix and not host_part.lower().endswith(
                    (".test", ".local", ".invalid", ".example")
                ):
                    continue
                # Guard against abbreviations like "Rs.500" or "e.g."
                if ext_check.suffix and ext_check.suffix.isdigit():
                    continue

        with_scheme = deobf if "://" in deobf else f"http://{deobf}"
        try:
            parsed = urlparse(with_scheme)
            host = (parsed.hostname or "").lower().strip(".")
        except ValueError:
            continue
        if not host:
            continue

        ext = _EXTRACTOR(host)
        if _is_ipv4(host):
            registrable = host
            subdomain = ""
            domain = host
            suffix = ""
        elif ext.suffix:
            registrable = f"{ext.domain}.{ext.suffix}"
            subdomain = ext.subdomain
            domain = ext.domain
            suffix = ext.suffix
        else:
            # Reserved test TLDs like .test
            labels = host.split(".")
            registrable = ".".join(labels[-2:]) if len(labels) >= 2 else host
            subdomain = ".".join(labels[:-2]) if len(labels) > 2 else ""
            domain = labels[-2] if len(labels) >= 2 else host
            suffix = labels[-1] if len(labels) >= 2 else ""

        norm_url = f"{parsed.scheme.lower()}://{parsed.netloc}{parsed.path or ''}"
        if parsed.query:
            norm_url += f"?{parsed.query}"

        if norm_url in seen_normalized:
            continue
        seen_normalized.add(norm_url)

        results.append(
            ExtractedURL(
                raw=raw_token,
                normalized_url=norm_url,
                display_url=defang_url(norm_url),
                scheme=parsed.scheme.lower(),
                host=host,
                subdomain=subdomain,
                domain=domain,
                suffix=suffix,
                registrable_domain=registrable,
                path=parsed.path or "",
                was_obfuscated=was_obfuscated,
                has_at_symbol="@" in parsed.netloc,
            )
        )
        if len(results) >= max_urls:
            break

    return results
