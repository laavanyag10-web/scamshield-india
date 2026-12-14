"""Unicode normalization and obfuscation mapping with exact original offset tracking."""

import unicodedata
from dataclasses import dataclass

# Zero-width and invisible formatting characters commonly injected to evade filters
_ZERO_WIDTH_CHARS = frozenset(
    {
        "\u200b",  # ZERO WIDTH SPACE
        "\u200c",  # ZERO WIDTH NON-JOINER
        "\u200d",  # ZERO WIDTH JOINER
        "\u200e",  # LEFT-TO-RIGHT MARK
        "\u200f",  # RIGHT-TO-LEFT MARK
        "\ufeff",  # ZERO WIDTH NO-BREAK SPACE / BOM
        "\u00ad",  # SOFT HYPHEN
        "\u2060",  # WORD JOINER
    }
)

# Common Cyrillic / Greek / Latin homoglyph look-alikes mapped to ASCII lowercase
_CONFUSABLES: dict[str, str] = {
    # Cyrillic
    "а": "a",
    "е": "e",
    "ё": "e",
    "і": "i",
    "ї": "i",
    "о": "o",
    "р": "p",
    "с": "c",
    "у": "y",
    "х": "x",
    "к": "k",
    "м": "m",
    "н": "h",
    "т": "t",
    "в": "b",
    # Greek
    "α": "a",
    "β": "b",
    "ε": "e",
    "ι": "i",
    "κ": "k",
    "ν": "v",
    "ο": "o",
    "ρ": "p",
    "τ": "t",
    "χ": "x",
    # Typographic dashes / quotes
    "\u2010": "-",
    "\u2011": "-",
    "\u2012": "-",
    "\u2013": "-",
    "\u2014": "-",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
}

_LEET_MAP: dict[str, str] = {
    "0": "o",
    "1": "i",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "@": "a",
    "$": "s",
}


@dataclass(frozen=True)
class NormalizedText:
    """Normalized representations paired with exact original character spans."""

    original: str
    normalized: str
    deobfuscated: str
    orig_spans: list[tuple[int, int]]

    def map_span(self, norm_start: int, norm_end: int) -> tuple[int, int]:
        """Map a [norm_start, norm_end) span back to [orig_start, orig_end)."""
        if not self.orig_spans or norm_start >= norm_end:
            return (0, 0)
        clamped_start = max(0, min(norm_start, len(self.orig_spans) - 1))
        clamped_end = max(clamped_start + 1, min(norm_end, len(self.orig_spans)))
        return (self.orig_spans[clamped_start][0], self.orig_spans[clamped_end - 1][1])


def _collapse_spaced_letters(
    chars: list[str], spans: list[tuple[int, int]]
) -> tuple[list[str], list[tuple[int, int]]]:
    """Collapse obfuscated spaced ASCII letters such as 'k y c' -> 'kyc' or 'o t p' -> 'otp'.

    Only triggers on sequences of 3+ single ASCII letters separated by single spaces,
    surrounded by non-alphanumeric boundaries.
    """
    out_chars: list[str] = []
    out_spans: list[tuple[int, int]] = []
    n = len(chars)
    i = 0

    def _is_ascii_letter(ch: str) -> bool:
        return "a" <= ch <= "z"

    while i < n:
        # Check if we're at a word boundary starting a standalone single ASCII letter
        prev_ok = i == 0 or not chars[i - 1].isalnum()
        first_end_ok = i + 1 == n or not chars[i + 1].isalnum()
        if prev_ok and _is_ascii_letter(chars[i]) and first_end_ok:
            j = i
            letters: list[tuple[str, tuple[int, int]]] = [(chars[j], spans[j])]
            while (
                j + 2 < n
                and chars[j + 1] == " "
                and _is_ascii_letter(chars[j + 2])
                and (j + 3 == n or not chars[j + 3].isalnum())
            ):
                j += 2
                letters.append((chars[j], spans[j]))
            if len(letters) >= 3:
                for ch, sp in letters:
                    out_chars.append(ch)
                    out_spans.append(sp)
                i = j + 1
                continue

        out_chars.append(chars[i])
        out_spans.append(spans[i])
        i += 1

    return out_chars, out_spans


def _apply_mixed_token_leetspeak(text: str) -> str:
    """Apply leetspeak replacements only inside mixed alphanumeric/symbol tokens.

    Prevents corrupting standalone numbers like '5000', '1930', or '24'.
    """
    chars = list(text)
    n = len(chars)
    i = 0
    while i < n:
        if not chars[i].isspace():
            j = i
            while j < n and not chars[j].isspace():
                j += 1
            token = chars[i:j]
            has_letter = any("a" <= c <= "z" for c in token)
            has_leet_char = any(c in _LEET_MAP for c in token)
            if has_letter and has_leet_char:
                for k in range(i, j):
                    if chars[k] in _LEET_MAP:
                        chars[k] = _LEET_MAP[chars[k]]
            i = j
        else:
            i += 1
    return "".join(chars)


def normalize_text(text: str) -> NormalizedText:
    """Normalize text for pattern matching while preserving original character offsets."""
    if not text:
        return NormalizedText(original="", normalized="", deobfuscated="", orig_spans=[])

    raw_chars: list[str] = []
    raw_spans: list[tuple[int, int]] = []

    for idx, ch in enumerate(text):
        if ch in _ZERO_WIDTH_CHARS:
            continue

        # Decompose/compatibility-normalize character (handles mathematical bold, fullwidth, etc.)
        nfkc = unicodedata.normalize("NFKC", ch)
        for sub_ch in nfkc:
            # Drop combining diacritical marks injected as obfuscation on Latin letters,
            # but keep Devanagari vowel signs / matras (category Mc/Mn in Devanagari block).
            cat = unicodedata.category(sub_ch)
            if cat == "Mn" and not ("\u0900" <= sub_ch <= "\u097f"):
                continue

            lowered = sub_ch.lower()
            mapped = _CONFUSABLES.get(lowered, lowered)

            if mapped.isspace():
                if raw_chars and raw_chars[-1] == " ":
                    prev_start, _ = raw_spans[-1]
                    raw_spans[-1] = (prev_start, idx + 1)
                else:
                    raw_chars.append(" ")
                    raw_spans.append((idx, idx + 1))
            else:
                raw_chars.append(mapped)
                raw_spans.append((idx, idx + 1))

    collapsed_chars, collapsed_spans = _collapse_spaced_letters(raw_chars, raw_spans)
    normalized = "".join(collapsed_chars)
    deobfuscated = _apply_mixed_token_leetspeak(normalized)

    return NormalizedText(
        original=text,
        normalized=normalized,
        deobfuscated=deobfuscated,
        orig_spans=collapsed_spans,
    )
