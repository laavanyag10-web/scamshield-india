"""Rule engine loading YAML rules and returning matched reasons + original highlight spans."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import regex as re
import yaml

from app.core.text_normalize import NormalizedText

RULES_FILE = Path(__file__).resolve().parent / "rules.yaml"
REGEX_TIMEOUT_SECONDS = 0.25


@dataclass(frozen=True)
class CompiledRule:
    """A single compiled rule loaded from rules.yaml."""

    id: str
    category: str
    weight: int
    severity: str
    title: str
    explanation: str
    advice: str
    patterns: tuple[re.Pattern[str], ...]


@dataclass(frozen=True)
class RuleMatch:
    """Result of a rule firing on the analyzed text."""

    rule: CompiledRule
    spans: list[tuple[int, int]]


@lru_cache
def load_rules(path: Path = RULES_FILE) -> tuple[CompiledRule, ...]:
    """Load and compile rules from YAML."""
    with path.open("r", encoding="utf-8") as fh:
        data: dict[str, Any] = yaml.safe_load(fh) or {}

    compiled: list[CompiledRule] = []
    for entry in data.get("rules", []):
        patterns = tuple(
            re.compile(pat, re.IGNORECASE | re.UNICODE)
            for pat in entry.get("patterns", [])
        )
        compiled.append(
            CompiledRule(
                id=str(entry["id"]),
                category=str(entry["category"]),
                weight=int(entry["weight"]),
                severity=str(entry["severity"]),
                title=str(entry["title"]),
                explanation=str(entry["explanation"]),
                advice=str(entry.get("advice", "")),
                patterns=patterns,
            )
        )
    return tuple(compiled)


def _merge_spans(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent character spans."""
    if not spans:
        return []
    ordered = sorted(spans, key=lambda s: (s[0], s[1]))
    merged: list[tuple[int, int]] = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def evaluate_rules(
    norm_text: NormalizedText, rules: tuple[CompiledRule, ...] | None = None
) -> list[RuleMatch]:
    """Run all rules against both normalized and deobfuscated text with ReDoS timeouts."""
    if not norm_text.normalized:
        return []

    active_rules = rules if rules is not None else load_rules()
    matches: list[RuleMatch] = []

    for rule in active_rules:
        raw_orig_spans: list[tuple[int, int]] = []
        for pattern in rule.patterns:
            for candidate in (norm_text.normalized, norm_text.deobfuscated):
                try:
                    for m in pattern.finditer(candidate, timeout=REGEX_TIMEOUT_SECONDS):
                        orig_start, orig_end = norm_text.map_span(m.start(), m.end())
                        if orig_end > orig_start:
                            raw_orig_spans.append((orig_start, orig_end))
                except TimeoutError:
                    # Guard against adversarial catastrophic regex input
                    continue

        if raw_orig_spans:
            matches.append(RuleMatch(rule=rule, spans=_merge_spans(raw_orig_spans)))

    return matches
