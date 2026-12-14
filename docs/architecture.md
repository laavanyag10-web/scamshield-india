# Architecture — ScamShield India

## Design Principles

1. **Zero link fetching:** Extracted URLs are NEVER visited or resolved over HTTP by the backend or frontend. All link checks rely strictly on local parsing (`tldextract` offline PSL), structural heuristics, brand lookalike analysis, Google Safe Browsing / cached phishing feeds, and RDAP registry metadata.
2. **Privacy by default:** Submitted message text is processed in memory and immediately discarded. Logs scrub URLs, phone numbers, and emails via `PrivacyLogFilter`. SQLite stores only anonymous aggregate counters (`aggregate_stats`) and optional redacted feedback (`opt_in_feedback`) when the user explicitly opts in.
3. **Graceful degradation:** Missing API keys (`GOOGLE_SAFE_BROWSING_API_KEY`), unreachable feeds/RDAP, or a missing ML artifact do not break analysis—skipped checks are clearly surfaced in `skipped_checks`.

## High-Level Data Flow

```
User (React UI)
   │  POST /api/check { text | url }
   ▼
FastAPI SecurityHeadersMiddleware + SlowAPI Rate Limiter
   │
   ▼
Analysis Pipeline (in-memory only)
   ├──► text_normalize.py  (NFKC, confusables, spaced letters, leetspeak + orig_spans)
   │        └──► rules.py  (rules.yaml + regex timeouts ──► matches + highlight spans)
   ├──► url_extract.py     (de-obfuscate hxxp/[.], offline tldextract, defang display_url)
   │        ├──► url_analysis.py + lookalike.py (brands.yaml + Levenshtein)
   │        ├──► reputation.py (Google Safe Browsing v4 batch + local OpenPhish/URLhaus cache)
   │        └──► domain_age.py (rdap.org registration date + TTL cache)
   └──► ml_classifier.py   (TF-IDF word+char + LogisticRegression)
   │
   ▼
scoring.py (weighted combination + hard safety overrides + confidence + sorted reasons)
   │
   ├──► Increment anonymous aggregate counters in SQLite (no message text)
   └──► Return CheckResponse (defanged links, highlights, reasons, advice, disclaimer)
```

## Key Directories

- `backend/app/analysis/` — Modular, testable signal detectors and scoring.
- `backend/app/core/` — Privacy logging filter, PII/URL redaction, rate limiting, text normalization.
- `backend/ml/` — Synthetic training generator, held-out test generator, training, and evaluation scripts.
- `frontend/src/` — React 18 + TypeScript + Tailwind UI with English/Hindi i18n, dark/light mode, and family education guide.
