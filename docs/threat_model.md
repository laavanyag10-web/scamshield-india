# Threat Model (STRIDE) — ScamShield India

This document evaluates security, privacy, and abuse risks for ScamShield India and documents the implemented mitigations.

## System Scope & Assets

- **Assets:** Submitted suspicious messages (ephemeral, never persisted), optional API keys (`GOOGLE_SAFE_BROWSING_API_KEY`, `PHISHTANK_APP_KEY`), SQLite database (`aggregate_stats`, redacted `opt_in_feedback`), and server availability.
- **Trust boundaries:** Untrusted user input (`POST /api/check`, `POST /api/feedback`) → FastAPI API boundary → Outbound reputation/RDAP calls (strictly to Google/OpenPhish/URLhaus/rdap.org, NEVER to user-submitted URLs).

## STRIDE Analysis

| Category | Threat | Impact | Mitigation Implemented |
|---|---|---|---|
| **Spoofing** | Attackers send crafted URLs (`sbi.co.in.evil.test`, `amaz0n-support.test`, punycode) or spoofed brand names to trick users. | Users trust lookalike phishing links. | `lookalike.py` + `brands.yaml` checks official domain exact/subdomain matches, embedded brand keywords, homoglyphs/punycode, and Levenshtein edit distance. |
| **Tampering** | **Feed poisoning / malicious feed responses** from external phishing feeds or RDAP endpoints. | False flags or parser crashes. | Feeds are parsed strictly line-by-line for `http(s)://` URLs with line caps (`25,000`), JSON parsing errors are caught cleanly, and failures degrade to `unavailable` without crashing. |
| **Repudiation / Privacy Leakage** | **Submitted user messages contain OTPs, bank numbers, or phone numbers** and leak into logs or DB. | Exposure of sensitive PII / credentials. | Messages are processed in memory and discarded. `PrivacyLogFilter` scrubs URLs, phones, and emails from logs. Feedback storage is strictly opt-in and runs `redact_sensitive_text()` (redacting URLs, UPI IDs, emails, phones, Aadhaar, PAN, and account numbers) before SQLite insertion. |
| **Information Disclosure** | **API key leakage** or **Oracle abuse** (scammers probing exact rule weights/regexes to tune bypasses). | Quota theft or evasion tuning. | API keys load via `.env` / `Field(repr=False)` and are never committed or returned. `/api/check` never exposes rule weights, thresholds, or raw regex patterns. |
| **Denial of Service** | **ReDoS (catastrophic regex backtracking)**, huge request payloads, or high-volume scraping. | CPU exhaustion or Safe Browsing quota exhaustion. | `regex` library enforces per-match timeouts (`0.25s`–`0.5s`), input is capped at `5,000` chars (`CheckRequest`) and `32 KB` HTTP body (`SecurityHeadersMiddleware`), and SlowAPI enforces per-IP rate limits (`30/hour` checks, `20/hour` feedback). |
| **Elevation / Client-Side Execution (XSS & SSRF)** | **XSS** via `<script>` tags inside pasted scam messages; **SSRF / Malware infection** if the backend fetched user links; **accidental click-through** on displayed links. | Code execution in user browser or server compromise. | React renders highlighted text strictly via plain text nodes (no `dangerouslySetInnerHTML`), FastAPI sets `X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY`, backend NEVER connects to user URL hosts (verified in `test_scoring_and_api.py`), and all output links are defanged (`hxxps://example[.]com`). |
