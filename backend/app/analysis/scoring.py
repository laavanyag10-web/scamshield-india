"""Weighted risk scoring, hard overrides, confidence calculation, and advice generation."""

from dataclasses import dataclass

from app.analysis.domain_age import DomainAgeResult
from app.analysis.ml_classifier import MLPrediction
from app.analysis.reputation import ReputationOutcome
from app.analysis.rules import RuleMatch
from app.analysis.url_analysis import StructuralURLResult
from app.schemas.check import ConfidenceType, ReasonItem, VerdictType

DISCLAIMER_TEXT = (
    "ScamShield India is a helper tool and does not guarantee a message is safe or fraudulent. "
    "If you have lost money to a scam, call 1930 or report at cybercrime.gov.in immediately. "
    "Never share OTPs, PINs, or passwords with anyone."
)

_SEVERITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1, "positive": 0}


@dataclass(frozen=True)
class ScoringResult:
    """Final verdict, score, confidence, sorted reasons, and advice."""

    verdict: VerdictType
    verdict_label: str
    score: int
    confidence: ConfidenceType
    reasons: list[ReasonItem]
    advice: list[str]


def _verdict_from_score(score: int) -> tuple[VerdictType, str]:
    if score >= 65:
        return ("likely_scam", "Likely scam")
    if score >= 30:
        return ("suspicious", "Suspicious")
    return ("safe", "Looks safe, stay careful")


def compute_score_and_verdict(
    rule_matches: list[RuleMatch],
    url_results: list[StructuralURLResult],
    reputation_map: dict[str, ReputationOutcome],
    domain_ages: dict[str, DomainAgeResult],
    ml_prediction: MLPrediction,
    has_text: bool,
) -> ScoringResult:
    """Combine all independent signals into a 0-100 risk score and plain-language verdict."""
    raw_score = 0.0
    weighted_reasons: list[tuple[int, ReasonItem]] = []
    advice_set: list[str] = []

    def _add_advice(item: str) -> None:
        if item and item not in advice_set:
            advice_set.append(item)

    # Track independent signal families that agree on risk
    risk_families: set[str] = set()
    legit_families: set[str] = set()

    has_credential_request = False
    has_urgency = False
    has_reputation_hit = False
    has_lookalike = False
    has_any_link = len(url_results) > 0

    # 1. Rule engine contributions
    positive_rule_sum = 0
    for match in rule_matches:
        r = match.rule
        raw_score += r.weight
        if r.weight > 0:
            positive_rule_sum += r.weight
            risk_families.add("rules")
            if r.category == "credential_request":
                has_credential_request = True
            if r.category == "urgency_threat":
                has_urgency = True
        else:
            legit_families.add("legit_patterns")

        weighted_reasons.append(
            (
                abs(r.weight),
                ReasonItem(
                    id=r.id,
                    category=r.category,
                    title=r.title,
                    explanation=r.explanation,
                    severity=r.severity,  # type: ignore[arg-type]
                ),
            )
        )
        _add_advice(r.advice)

    # 2. Structural & lookalike URL contributions (take max per link + partial bonus if multiple)
    for idx, ures in enumerate(url_results):
        if ures.score_contribution > 0:
            factor = 1.0 if idx == 0 else 0.5
            raw_score += ures.score_contribution * factor
            risk_families.add("url_structure")

        if ures.lookalike.lookalike_of:
            has_lookalike = True
            risk_families.add("lookalike")
            weighted_reasons.append(
                (
                    38,
                    ReasonItem(
                        id=f"lookalike_{idx}",
                        category="lookalike_domain",
                        title=f"Link mimics {ures.lookalike.lookalike_of}",
                        explanation=(
                            f"The link uses '{ures.url.registrable_domain}', which resembles or embeds "
                            f"'{ures.lookalike.lookalike_of}' instead of its official domain."
                        ),
                        severity="critical",
                    ),
                )
            )
            _add_advice(
                f"Do not click the link. Visit {ures.lookalike.lookalike_of}'s official website or app directly."
            )
        elif ures.lookalike.is_official_brand_domain:
            legit_families.add("official_domain")
            raw_score -= 10
            weighted_reasons.append(
                (
                    10,
                    ReasonItem(
                        id=f"official_domain_{idx}",
                        category="legitimacy_signal",
                        title="Link points to an official verified domain",
                        explanation=f"'{ures.url.registrable_domain}' matches a known official domain.",
                        severity="positive",
                    ),
                )
            )

        # Add other structural reasons if not solely the lookalike line
        non_lookalike_signals = [
            s for s in ures.signals if s not in ures.lookalike.reasons
        ]
        if non_lookalike_signals:
            weighted_reasons.append(
                (
                    min(28, ures.score_contribution),
                    ReasonItem(
                        id=f"url_structure_{idx}",
                        category="link_risk",
                        title="Suspicious link structure",
                        explanation="; ".join(non_lookalike_signals) + ".",
                        severity="high" if ures.score_contribution >= 20 else "medium",
                    ),
                )
            )

        # 3. Reputation hits
        rep = reputation_map.get(ures.url.normalized_url)
        if rep and rep.status == "flagged":
            has_reputation_hit = True
            risk_families.add("reputation")
            raw_score += 50
            weighted_reasons.append(
                (
                    50,
                    ReasonItem(
                        id=f"reputation_flagged_{idx}",
                        category="reputation",
                        title="Flagged as a known scam or phishing link",
                        explanation=(
                            f"Matched in {rep.source or 'threat reputation databases'}. "
                            "Do not open this link."
                        ),
                        severity="critical",
                    ),
                )
            )

        # 4. RDAP Domain age
        age = domain_ages.get(ures.url.registrable_domain)
        if age and age.status == "known" and age.age_days is not None:
            if age.age_days < 30:
                risk_families.add("domain_age")
                raw_score += 22
                weighted_reasons.append(
                    (
                        22,
                        ReasonItem(
                            id=f"young_domain_{idx}",
                            category="domain_age",
                            title=f"Website domain was registered only {age.age_days} days ago",
                            explanation=(
                                "Scammers frequently create fresh domains and abandon them within days "
                                "before banks or authorities block them."
                            ),
                            severity="high",
                        ),
                    )
                )
            elif age.age_days >= 365 * 2:
                legit_families.add("established_domain")

    # 5. ML classifier signal (contributes up to 22 points; never solely decides verdict)
    if ml_prediction.available and ml_prediction.scam_probability is not None and has_text:
        prob = ml_prediction.scam_probability
        if prob >= 0.72:
            ml_pts = int(round((prob - 0.5) * 44))  # max ~22
            raw_score += ml_pts
            risk_families.add("ml")
            weighted_reasons.append(
                (
                    ml_pts,
                    ReasonItem(
                        id="ml_language_pattern",
                        category="ml_classifier",
                        title="Message phrasing closely matches common scam texts",
                        explanation=(
                            "Our text model detected wording patterns frequently seen in fraudulent messages."
                        ),
                        severity="medium",
                    ),
                )
            )
        elif prob <= 0.25 and positive_rule_sum == 0:
            raw_score -= 8
            legit_families.add("ml_legit")

    # 6. No-link, no-risk bonus for clean short messages
    if not has_any_link and positive_rule_sum == 0 and has_text:
        legit_families.add("no_links_no_risk")

    # Clamp baseline score
    score = max(0, min(100, int(round(raw_score))))

    # 7. Hard safety overrides
    if has_reputation_hit:
        score = max(score, 75)

    if has_credential_request and (has_urgency or has_any_link):
        score = max(score, 48)
        if has_lookalike or (has_urgency and has_any_link):
            score = max(score, 68)

    if has_lookalike and (positive_rule_sum > 0 or has_any_link):
        score = max(score, 52)
        if positive_rule_sum >= 18:
            score = max(score, 70)

    score = max(0, min(100, score))
    verdict, verdict_label = _verdict_from_score(score)

    # 8. Confidence level based on agreement across independent signal families
    if verdict in {"likely_scam", "suspicious"}:
        if len(risk_families) >= 3 or has_reputation_hit:
            confidence: ConfidenceType = "high"
        elif len(risk_families) == 2:
            confidence = "medium"
        else:
            confidence = "low"
    else:
        if len(legit_families) >= 2 and not risk_families:
            confidence = "high"
        elif not risk_families:
            confidence = "medium"
        else:
            confidence = "low"

    # Sort reasons: risk signals first (by weight & severity), then positive/reassuring signals
    weighted_reasons.sort(
        key=lambda item: (
            0 if item[1].severity == "positive" else 1,
            item[0],
            _SEVERITY_ORDER.get(item[1].severity, 0),
        ),
        reverse=True,
    )
    reasons = [item[1] for item in weighted_reasons[:8]]

    if not reasons:
        reasons.append(
            ReasonItem(
                id="no_scam_patterns",
                category="legitimacy_signal",
                title="No obvious scam patterns or risky links found",
                explanation=(
                    "We did not find common fraud keywords, urgency tricks, or suspicious links. "
                    "Still stay cautious before sharing personal details or sending money."
                ),
                severity="positive",
            )
        )

    # Default next-step advice tuned to verdict
    if verdict in {"likely_scam", "suspicious"}:
        _add_advice("Do not click any link, scan any QR code, or call phone numbers listed in the message.")
        _add_advice("Never share OTPs, UPI PINs, CVVs, or screen-sharing codes with anyone.")
        _add_advice("Block the sender and report spam in your SMS/WhatsApp app.")
        _add_advice(
            "If you shared details or lost money, call 1930 immediately and report at cybercrime.gov.in."
        )
    else:
        _add_advice("Even when a message looks safe, never share OTPs, PINs, or passwords.")
        _add_advice("Always verify financial requests inside your bank or UPI app directly.")

    return ScoringResult(
        verdict=verdict,
        verdict_label=verdict_label,
        score=score,
        confidence=confidence,
        reasons=reasons,
        advice=advice_set[:5],
    )
