# ScamShield India — Scam Message & Link Checker

**Live Demo:** https://scamshield-india-81cg.onrender.com  
**API Docs:** https://scamshield-india-81cg.onrender.com/docs

ScamShield India is an explainable, privacy-first web application where anyone can paste a suspicious SMS, WhatsApp forward, email, or link and receive a plain-language verdict (**Looks safe, stay careful** / **Suspicious** / **Likely scam**) with highlighted red-flag phrases, safe defanged link analysis, and immediate next-step advice.

It is specifically tuned for fraud patterns common in India: fake bank KYC/PAN alerts, UPI QR/collect-request refund tricks, electricity disconnection threats, fake India Post/customs parcels, "digital arrest" threats, and paid internship or Telegram task scams across **English, Hindi (Devanagari), and Hinglish**.

---

## Key Features

- **Explainable verdicts:** Highlights exact suspicious phrases in the original message (with hover/focus tooltips) and lists plain-language reasons.
- **Safe link inspection (zero link visiting):** Never opens or fetches URLs found in messages. Inspects structure, URL shorteners, IP hosts, brand lookalikes (`amaz0n-support.test`, `sbi-kyc-update.xyz`), public phishing feeds (OpenPhish/URLhaus), Google Safe Browsing v4, and RDAP domain age.
- **Hybrid detection (Rules + URL + ML):** Combines transparent YAML rules (including negative-weight legitimacy signals to reduce false positives), lookalike/reputation checks, and a scikit-learn TF-IDF + Logistic Regression classifier.
- **Privacy by default:** Submitted messages are processed in memory and discarded immediately. No message text or full URLs are logged or stored unless the user explicitly opts into redacted feedback.
- **Graceful degradation:** Works fully offline or without API keys/ML model, clearly reporting which checks were skipped.
- **Accessible & bilingual UI:** English and Hindi toggle, light/dark mode, large readable typography, and a printable *"Common Scams in India"* family education guide.

---

## Architecture

```
Message / Link ──► [Text Normalization + YAML Rule Engine] ──┐
                                                             │
Extracted URLs ──► [Structure + Brand Lookalike (brands.yaml)]├─► Weighted Score + Overrides ──► Verdict + Highlights + Advice
               ├──► [Google Safe Browsing + Phishing Feeds]  │
               └──► [RDAP Domain Age]                        │
                                                             │
Message Text   ──► [TF-IDF + Logistic Regression Classifier]─┘
```

See [docs/architecture.md](docs/architecture.md), [docs/scoring.md](docs/scoring.md), and [docs/threat_model.md](docs/threat_model.md).

---

## Evaluation Results (Held-Out Test Set)

Evaluated strictly on a separate hand-written dataset of **220 balanced messages** (`backend/ml/data/test_set.csv`: 110 scams, 110 legitimate including hard negatives) never used during training:

| Metric | ML Classifier Alone (0.50 threshold) |
|---|---:|
| **Precision** | **95.0%** |
| **Recall** | **87.3%** |
| **F1 Score** | **91.0%** |
| **Accuracy** | **91.4%** |
| **Confusion Matrix** | TP=96, FP=5, TN=105, FN=14 |

Full error analysis and limitations are documented in [docs/evaluation.md](docs/evaluation.md).

---

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend API & Swagger UI: `http://localhost:8000/docs`

### Option 2: Local Development (Python + Node)

**Backend:**
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## Configuration (Optional API Keys)

Copy `.env.example` to `.env`. The app works without any API keys:

| Variable | Description |
|---|---|
| `GOOGLE_SAFE_BROWSING_API_KEY` | Optional Google Safe Browsing API v4 key (free tier via Google Cloud Console -> Enable *Safe Browsing API* -> Create API key). |
| `ENABLE_PHISHING_FEEDS` | Set `true` to periodically cache public OpenPhish/URLhaus feeds locally (`false` for strict offline mode). |
| `ENABLE_RDAP_LOOKUP` | Set `true` to check domain registration age via `rdap.org`. |
| `RATE_LIMIT_CHECKS` | Default `30/hour` per IP. |

---

## API Overview

- `POST /api/check` — Analyze `{ "text": "..." }` or `{ "url": "..." }`. Returns verdict, score, confidence, reasons, highlight offsets, defanged links, advice, skipped checks, and disclaimer.
- `POST /api/feedback` — Submit opt-in feedback (`redacted_text` is stripped of phones, emails, UPI IDs, URLs, Aadhaar, PAN before storage).
- `GET /api/stats` — Anonymous aggregate check counts and verdict distribution.
- `GET /api/health` — Service health & active integration flags.
- Interactive OpenAPI docs at `/docs`.

---

## Running Tests & Training ML

```bash
# Backend tests + coverage + lint + type-check
cd backend
pytest --cov=app.analysis --cov=app.core --cov-fail-under=80 --cov-report=term-missing
ruff check app ml tests
mypy app

# Re-generate synthetic data, re-train, and re-evaluate
python -m ml.generate_data
python -m ml.train
python -m ml.evaluate

# Frontend tests, lint, and production build
cd ../frontend
npm test
npm run lint
npm run build
```

---

## Free-Tier Deployment Guide

- **Single-service (Railway / Render / Fly.io):** Deploy the root [Dockerfile](Dockerfile) directly — it builds the React UI and serves both the UI and FastAPI `/api/*` endpoints from port `8000`.
- **Split deployment:** Deploy `backend/Dockerfile` to Render/Railway/Fly.io (with `CORS_ORIGINS` set to your frontend URL) and deploy `frontend/` (`npm run build`, `dist/`) to Vercel, Netlify, or Cloudflare Pages with `VITE_API_BASE_URL` pointing to your deployed backend URL.

---

## Limitations & Future Work

- **Limitations:** ML training data is synthetic (for privacy and safety), regional languages beyond English/Hindi/Hinglish are not yet covered, and shortened URLs (`bit.ly`) are flagged as risky without expanding redirects.
- **Future improvements:** WhatsApp/Telegram bot integration, browser extension for email/webmail highlighting, OCR screenshot scanner for forwarded scam images, regional Indian languages (Tamil, Telugu, Bengali, Marathi, Kannada), and an anonymized community scam-trends dashboard.

---

## Disclaimer & Helpline (India)

ScamShield India is a helper tool and does not guarantee a message is safe or fraudulent. If you have lost money to a scam, call **1930** or report at **cybercrime.gov.in** immediately. Never share OTPs, PINs, or passwords with anyone.
