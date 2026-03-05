# PhishGuard AI OmniGuard — Tech Stack

> Every tool chosen for a reason. Free tier sufficient for hackathon. Production-ready patterns.

---

## Backend

| Layer | Technology | Version | Why |
|---|---|---|---|
| Web Framework | FastAPI | 0.111.0 | Async-native, auto OpenAPI docs, Pydantic integration, WebSocket support built-in |
| Language | Python | 3.11 | Best ML ecosystem, async improvements in 3.11, team familiarity |
| ASGI Server | Uvicorn | 0.30.0 | Production-grade ASGI. Used with Gunicorn workers in production |
| Data Validation | Pydantic v2 | 2.7.0 | Request/response schema validation, settings management via pydantic-settings |
| ORM | SQLAlchemy (async) | 2.0.30 | Async-first, type-safe, Alembic migration support |
| DB Migrations | Alembic | 1.13.0 | Auto-generates migrations from ORM model changes |
| Task Queue | Redis + asyncio | — | Detection event queuing, retraining pipeline, rate limit state |
| File Storage | MinIO | latest | S3-compatible local object storage for audio files and screenshots |
| HTTP Client | httpx | 0.27.0 | Async HTTP for external API calls (VirusTotal, GPTZero, WHOIS) |
| Rate Limiting | slowapi | 0.1.9 | FastAPI-native rate limiting middleware |

---

## Machine Learning

| Module | Technology | Version | Why |
|---|---|---|---|
| URL Classifier | XGBoost | 2.0.3 | Fast training, explainable feature importance, handles class imbalance, no GPU needed |
| Feature Extraction | scikit-learn | 1.4.2 | TF-IDF, preprocessing pipelines, LR first-pass classifier |
| Email Classifier (Stage 2) | HuggingFace Transformers | 4.41.0 | DistilBERT fine-tuning. 66% smaller than BERT, same accuracy on classification |
| Vishing Classifier | HuggingFace Transformers | 4.41.0 | BERT fine-tuned on call transcript social engineering corpus |
| AI Content Detection | GPTZero API + scikit-learn SVM | — | GPTZero: industry standard. SVM: offline fallback using stylometric features |
| Speech-to-Text | OpenAI Whisper (local) | large-v3 | Open-source, runs locally (no API cost), supports Hindi + English, accurate |
| Visual Similarity | ImageHash (pHash) | 4.3.1 | Perceptual hash comparison for brand page detection. No model needed. |
| QR Decoding | pyzbar + OpenCV | 0.1.9 / 4.9.0 | Fast, handles damaged QR codes, no external dependency |
| Model Serialization | joblib | 1.4.0 | Faster than pickle for scikit-learn/XGBoost models |
| Deep Learning Runtime | PyTorch (CPU) | 2.3.0 | DistilBERT/BERT inference. CPU-only for portability. |

---

## Web Crawler Agent

| Component | Technology | Version | Why |
|---|---|---|---|
| Browser Automation | Playwright (Python) | 1.44.0 | Full JS execution, network interception, screenshot, headless Chromium |
| Sandbox | Docker container | — | Isolated crawl environment. Prevents host compromise from malicious pages |
| JS Analysis | Custom parser + regex | — | Detects eval() abuse, base64 obfuscation, crypto miner signatures |
| HTML Parsing | BeautifulSoup4 | 4.12.3 | Form action extraction, link harvesting, iframe detection |

---

## Database & Storage

| Component | Technology | Version | Why |
|---|---|---|---|
| Primary DB | PostgreSQL | 15 | ACID compliance, JSON columns for threat metadata, production-grade |
| Cache / Queue | Redis | 7-alpine | API response caching (VirusTotal 1hr TTL), rate limit counters, event queue |
| Object Storage | MinIO | latest | Audio files, screenshots, model artifacts. S3-compatible API. |
| Async DB Driver | asyncpg | 0.29.0 | Fastest async PostgreSQL driver for Python |

---

## Chrome Extension

| Component | Technology | Why |
|---|---|---|
| Manifest Version | V3 | Required by Chrome. Service Worker replaces background pages. |
| Language | Vanilla JavaScript (ES2022) | No build step, no framework overhead, faster load, simpler debugging |
| DOM Parsing | Native browser APIs | No jQuery or libraries. querySelectorAll, MutationObserver for Gmail/Outlook |
| Storage | chrome.storage.local | Persists detection history, user preferences, cached verdicts |
| API Communication | fetch() with AbortController | Timeout handling on all backend calls |
| Build Tool | None (raw files) | Extension loads directly. No webpack/vite needed for MV3. |

---

## Frontend Dashboard

| Component | Technology | Version | Why |
|---|---|---|---|
| Framework | React | 18.3.1 | Component model suits panel-based dashboard. Huge ecosystem. |
| Build Tool | Vite | 5.2.0 | Fastest dev server, HMR, optimized production builds |
| Styling | TailwindCSS | 3.4.3 | Utility-first, no CSS files to maintain, consistent design system |
| Charts | Recharts | 2.12.7 | React-native charting. Donut, bar, line, sparkline all needed |
| Maps | React-Leaflet | 4.2.1 | Geographic threat map. Free, no API key, OpenStreetMap tiles |
| Real-time | Socket.io-client | 4.7.5 | WebSocket with auto-reconnect, fallback to polling |
| Icons | Lucide React | 0.379.0 | Clean, consistent icon set. Tree-shakable. |
| HTTP Client | Axios | 1.7.2 | Interceptors for auth headers, timeout, error normalization |
| Routing | React Router v6 | 6.23.1 | Client-side routing between dashboard panels |

---

## Infrastructure & DevOps

| Component | Technology | Why |
|---|---|---|
| Containerization | Docker + Docker Compose | One command to run the full stack locally and in production |
| Cloud Deployment | Railway (free tier) | Free, Git-based deploy, supports Docker, custom domains |
| CI/CD | GitHub Actions | Free for public repos. Runs tests on every push. |
| Reverse Proxy | Nginx (in dashboard Dockerfile) | Serves React build, handles SPA routing |
| Environment Management | python-dotenv + pydantic-settings | .env files locally, Railway env vars in production |
| Dependency Management | pip + requirements.txt (pinned) | Reproducible installs. No floating versions. |

---

## External APIs (All Free Tier)

| API | Usage | Free Limit | Fallback |
|---|---|---|---|
| VirusTotal | URL/domain reputation | 4 req/min, 500/day | Skip signal, degrade accuracy gracefully |
| GPTZero | AI-text detection | 10k words/month | Local SVM stylometric classifier |
| WhatsApp Business API | WhatsApp bot (Meta sandbox) | Free sandbox | Manual paste mode |
| AbuseIPDB | IP reputation scoring | 1000 req/day | Skip signal |
| python-whois | Domain age lookup | Unlimited (local) | No fallback needed |
| OpenPhish | Live phishing feed (training) | Free | Use cached dataset |

---

## Development Tools

| Tool | Purpose |
|---|---|
| Cursor (student plan) | Primary IDE with Claude Opus 4.6 for backend + ML code |
| AntiGravity | React dashboard scaffolding + Chrome extension prototype |
| Bolt.new | Quick UI component generation |
| GitHub Copilot (student) | Always-on autocomplete in VS Code |
| Jupyter Lab | ML exploration in ml-training/ notebooks only |
| Postman / HTTPie | API endpoint testing during development |
| Docker Desktop | Local container management |

---

## Dataset Sources (All Free / Open)

| Dataset | Content | Size | Source |
|---|---|---|---|
| PhishTank | Verified phishing URLs | ~500K URLs | phishtank.com (free download) |
| OpenPhish | Active phishing URLs feed | 10K–50K | openphish.com (free tier) |
| Alexa/Tranco Top 1M | Legitimate URL samples | 1M domains | tranco-list.eu |
| Nazario Phishing Corpus | Real phishing emails | ~8K emails | github.com/fishlang/phishing-corpus |
| Enron Email Dataset | Legitimate corporate emails | 500K emails | cs.cmu.edu/~enron |
| SpamAssassin Public Corpus | Spam + ham emails | ~6K emails | spamassassin.apache.org |
| Custom synthetic | AI-generated phishing emails | 2K generated | GPT-4 API (generate once, reuse) |

---

## Why Not These (Rejected Alternatives)

| Rejected | Chosen Instead | Reason |
|---|---|---|
| Flask | FastAPI | No async, no auto-validation, slower |
| TensorFlow | PyTorch | Heavier, more complex, PyTorch better for transformer fine-tuning |
| MongoDB | PostgreSQL | Detection logs need relational joins, ACID compliance |
| Next.js | React + Vite | Overkill for a dashboard. SSR not needed. Vite is faster to develop with. |
| Selenium | Playwright | Playwright is faster, modern API, better network interception |
| Django | FastAPI | Way too much overhead for an API-first backend |
| Supabase | PostgreSQL + SQLAlchemy | Supabase free tier has row limits. Direct PG is more controllable. |
