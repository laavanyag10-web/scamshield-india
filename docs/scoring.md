# Verdict & Risk Scoring (`scoring.py`)

ScamShield India combines multiple independent signals into a **0 to 100 risk score** and maps it to one of three plain-language verdicts.

## Verdict Bands

| Score Range | Verdict Key | User-Facing Label |
|---:|---|---|
| **0 – 29** | `safe` | Looks safe, stay careful |
| **30 – 64** | `suspicious` | Suspicious |
| **65 – 100** | `likely_scam` | Likely scam |

> ScamShield India never outputs "100% safe." Even clean messages include a reminder never to share OTPs or PINs.

## Signal Contributions

1. **Rule engine (`rules.yaml`)**
   - Scam tactics (credential/OTP requests, UPI QR/collect tricks, digital arrest, fake KYC, utility disconnection, courier/customs, task/internship fees, urgency) add positive risk points.
   - Legitimacy signals (e.g., standard *"Never share this OTP with anyone"* notice or normal debit/credit alert without links) apply negative weights to reduce false positives.
2. **URL structure & lookalike detection (`url_analysis.py`, `lookalike.py`)**
   - Official brand domains (`hdfcbank.com`, `sbi.co.in`, `indiapost.gov.in`, etc.) reduce risk slightly (`-10`).
   - Lookalike/typosquatted domains, brand keywords inside unrelated domains, subdomain impersonation, URL shorteners, raw IP hosts, `@` in URLs, and risky TLDs add risk points.
3. **Threat reputation (`reputation.py`)**
   - Hits in Google Safe Browsing v4 or cached community phishing feeds add +50 points.
4. **Domain age (`domain_age.py`)**
   - Domains registered less than 30 days ago via RDAP add +22 points.
5. **ML Classifier (`ml_classifier.py`)**
   - When the model predicts high scam probability (`>= 0.72`), it adds up to +22 points; when strongly legitimate (`<= 0.25`) with zero positive rule hits, it subtracts 8 points. It **never** decides the verdict on its own.

## Hard Safety Overrides

- **Known phishing/malicious link:** Score is floored at **75** (`likely_scam`).
- **OTP/PIN/remote-access request + urgency or link:** Score is floored at **48** (`suspicious`), or **68** (`likely_scam`) if combined with a lookalike or both urgency and a link.
- **Lookalike domain + any scam pattern:** Score is floored at **52** (`suspicious`), or **70** (`likely_scam`) if strong scam patterns also fire.

## Confidence Indicator

Confidence (`low`, `medium`, `high`) reflects how many **independent signal families** agree (rules, URL structure, lookalike, reputation, RDAP domain age, ML classifier) rather than a single rule firing in isolation.
