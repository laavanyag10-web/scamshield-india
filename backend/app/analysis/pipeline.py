"""Main analysis pipeline orchestrating text rules, URL analysis, reputation, RDAP, and ML."""

import asyncio
from dataclasses import dataclass

import httpx

from app.analysis.domain_age import DomainAgeResult, RDAPCache, lookup_domain_age
from app.analysis.ml_classifier import ScamMLClassifier
from app.analysis.reputation import PhishingFeedCache, check_urls_reputation
from app.analysis.rules import evaluate_rules
from app.analysis.scoring import DISCLAIMER_TEXT, compute_score_and_verdict
from app.analysis.url_analysis import StructuralURLResult, analyze_url_structure
from app.analysis.url_extract import extract_urls
from app.core.text_normalize import normalize_text
from app.schemas.check import CheckResponse, HighlightSpan, LinkAnalysisResult


@dataclass
class AnalysisRuntime:
    """Shared runtime caches and optional ML model held on app.state."""

    feed_cache: PhishingFeedCache
    rdap_cache: RDAPCache
    ml_classifier: ScamMLClassifier


def _mentions_bank_or_govt(normalized_text: str) -> bool:
    keywords = (
        "bank",
        "sbi",
        "hdfc",
        "icici",
        "axis",
        "kotak",
        "kyc",
        "pan",
        "aadhaar",
        "upi",
        "paytm",
        "phonepe",
        "gov",
        "police",
        "trai",
        "income tax",
        "india post",
    )
    return any(k in normalized_text for k in keywords)


async def run_analysis_pipeline(
    text: str | None,
    url: str | None,
    runtime: AnalysisRuntime,
    http_client: httpx.AsyncClient | None = None,
) -> tuple[CheckResponse, list[str]]:
    """Analyze message text and/or a single URL completely in memory.

    Returns (CheckResponse, matched_categories_for_anonymous_stats).
    """
    raw_text = (text or "").strip()
    raw_url = (url or "").strip()

    combined_for_urls = raw_text if raw_text else raw_url
    if raw_text and raw_url and raw_url not in raw_text:
        combined_for_urls = f"{raw_text}\n{raw_url}"

    norm = normalize_text(raw_text)
    rule_matches = evaluate_rules(norm) if raw_text else []

    extracted_urls = extract_urls(combined_for_urls)
    bank_or_govt_context = _mentions_bank_or_govt(norm.normalized) if raw_text else False
    structural_results: list[StructuralURLResult] = [
        analyze_url_structure(u, message_mentions_bank_or_govt=bank_or_govt_context)
        for u in extracted_urls
    ]

    skipped_checks: list[str] = []

    async def _run_network_lookups(client: httpx.AsyncClient) -> tuple[dict, dict[str, DomainAgeResult]]:
        rep_task = check_urls_reputation(extracted_urls, runtime.feed_cache, client)
        unique_domains_urls = []
        seen_reg: set[str] = set()
        for u in extracted_urls:
            if u.registrable_domain not in seen_reg:
                seen_reg.add(u.registrable_domain)
                unique_domains_urls.append(u)

        rdap_tasks = [
            lookup_domain_age(u, runtime.rdap_cache, client) for u in unique_domains_urls
        ]
        (rep_map, rep_skipped), rdap_results = await asyncio.gather(
            rep_task,
            asyncio.gather(*rdap_tasks),
        )
        skipped_checks.extend(rep_skipped)

        age_map: dict[str, DomainAgeResult] = {}
        for u, (age_res, age_skip) in zip(unique_domains_urls, rdap_results, strict=True):
            age_map[u.registrable_domain] = age_res
            if age_skip and age_skip not in skipped_checks:
                skipped_checks.append(age_skip)
        return rep_map, age_map

    if extracted_urls:
        if http_client is not None:
            reputation_map, domain_age_map = await _run_network_lookups(http_client)
        else:
            async with httpx.AsyncClient() as client:
                reputation_map, domain_age_map = await _run_network_lookups(client)
    else:
        reputation_map = {}
        domain_age_map = {}

    ml_pred = runtime.ml_classifier.predict(norm.deobfuscated or raw_text)
    if raw_text and ml_pred.skip_reason:
        skipped_checks.append(ml_pred.skip_reason)

    scoring = compute_score_and_verdict(
        rule_matches=rule_matches,
        url_results=structural_results,
        reputation_map=reputation_map,
        domain_ages=domain_age_map,
        ml_prediction=ml_pred,
        has_text=bool(raw_text),
    )

    highlights: list[HighlightSpan] = []
    for match in rule_matches:
        for start, end in match.spans:
            if 0 <= start < end <= len(raw_text):
                highlights.append(
                    HighlightSpan(
                        start=start,
                        end=end,
                        rule_id=match.rule.id,
                        title=match.rule.title,
                        explanation=match.rule.explanation,
                        severity=match.rule.severity,  # type: ignore[arg-type]
                    )
                )
    highlights.sort(key=lambda h: (h.start, h.end))

    links_out: list[LinkAnalysisResult] = []
    for ures in structural_results:
        u = ures.url
        rep = reputation_map.get(u.normalized_url)
        age = domain_age_map.get(u.registrable_domain)
        links_out.append(
            LinkAnalysisResult(
                display_url=u.display_url,
                registrable_domain=u.registrable_domain,
                signals=ures.signals,
                reputation=rep.status if rep else "unavailable",  # type: ignore[arg-type]
                reputation_source=rep.source if rep else None,
                domain_age_days=age.age_days if age else None,
                domain_age_status=age.status if age else "unknown",  # type: ignore[arg-type]
                lookalike_of=ures.lookalike.lookalike_of,
                is_official_brand_domain=ures.lookalike.is_official_brand_domain,
            )
        )

    matched_categories = [
        m.rule.category for m in rule_matches if m.rule.weight > 0
    ]

    response = CheckResponse(
        verdict=scoring.verdict,
        verdict_label=scoring.verdict_label,
        score=scoring.score,
        confidence=scoring.confidence,
        reasons=scoring.reasons,
        highlights=highlights,
        links=links_out,
        advice=scoring.advice,
        skipped_checks=list(dict.fromkeys(skipped_checks)),
        ml_probability=round(ml_pred.scam_probability, 4)
        if ml_pred.scam_probability is not None
        else None,
        disclaimer=DISCLAIMER_TEXT,
    )
    return response, matched_categories
