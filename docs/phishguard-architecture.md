# PhishGuard OmniGuard — Project Folder Architecture

> Enterprise monorepo structure · 6 modules · Python + React + Chrome Extension

---

## Root Structure

```
phishguard-omniguard/
├── .cursorrules                    # Cursor AI system prompt — stack, naming, code standards
├── .env.example                    # All required env variables with placeholders. Never commit .env
├── .gitignore                      # Ignores: .env, models/*.pkl, data/, __pycache__, node_modules, dist/
├── docker-compose.yml              # Spins up: FastAPI + PostgreSQL + Redis + MinIO + Playwright worker
├── docker-compose.dev.yml          # Dev override — hot reload, exposed ports, verbose logging
├── Makefile                        # Shortcuts: make train, make test, make dev, make deploy
├── README.md                       # Setup guide, architecture diagram, API reference, onboarding
│
├── backend/
├── extension/
├── dashboard/
├── ml-training/
├── whatsapp-bot/
├── docs/
└── .github/
```

---

## backend/

> FastAPI Python backend — the intelligence hub of the entire platform

```
backend/
├── Dockerfile                      # Multi-stage build: builder → runtime. Final image ~400MB
├── requirements.txt                # Pinned versions. fastapi==0.111.0, not fastapi>=0.1
├── alembic.ini                     # Alembic config for DB migrations
├── pytest.ini                      # asyncio_mode=auto, coverage threshold 70%
│
├── app/
│   ├── main.py                     # FastAPI app factory. Routers, startup events, CORS, rate limiting
│   ├── config.py                   # All settings via pydantic-settings. Reads from .env
│   ├── dependencies.py             # get_db(), get_redis(), get_url_classifier() — injected into every route
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── analyze.py          # POST /analyze/url, /email, /text, /whatsapp
│   │       ├── crawl.py            # POST /crawl/site — triggers deep crawler agent
│   │       ├── voice.py            # POST /voice/analyze — audio file → Whisper STT → vishing classifier
│   │       ├── qr.py               # POST /qr/decode — QR image → decode → URL analysis
│   │       ├── feedback.py         # POST /feedback — logs user verdict, queues for retraining
│   │       ├── dashboard.py        # GET /dashboard/stats, WebSocket /ws/feed
│   │       └── health.py           # GET /health — checks DB, Redis, models loaded
│   │
│   ├── ml/
│   │   ├── url_classifier.py       # URLClassifier. XGBoost. predict(url) → {score, features, verdict}
│   │   ├── text_classifier.py      # Two-stage: TF-IDF fast pass → DistilBERT for uncertain cases
│   │   ├── vishing_classifier.py   # BERT-based. Detects manipulation tactics in transcripts
│   │   ├── ai_detector.py          # GPTZero API + local SVM fallback. → {ai_probability, perplexity}
│   │   ├── feature_extractor.py    # URLFeatureExtractor. Extracts all 38 features from raw URL
│   │   ├── social_eng_classifier.py# Detects 7 social engineering tactic categories in any text
│   │   └── visual_similarity.py    # pHash comparison against brand reference library
│   │
│   ├── crawler/
│   │   ├── agent.py                # CrawlerAgent. crawl(url) → CrawlReport. Orchestrates pipeline
│   │   ├── js_analyzer.py          # Detects: obfuscation, eval() abuse, crypto miners, keyloggers
│   │   ├── form_analyzer.py        # Detects credential harvesting. Checks form action vs page domain
│   │   ├── network_interceptor.py  # Intercepts all XHR/fetch. Flags calls to external domains
│   │   ├── redirect_follower.py    # Follows redirect chain. Flags chains >3 hops or risky TLDs
│   │   └── screenshot_taker.py     # Playwright screenshot → MinIO → visual similarity check
│   │
│   ├── voice/
│   │   ├── transcriber.py          # WhisperTranscriber. → {transcript, language, timestamps}
│   │   └── audio_processor.py      # Validates format, converts to WAV 16kHz mono for Whisper
│   │
│   ├── integrations/
│   │   ├── virustotal.py           # VirusTotalClient. Cached in Redis 1hr. Rate-limited 4/min
│   │   ├── whois_client.py         # get_domain_age(), get_registrar(). Falls back to python-whois
│   │   ├── gptzero.py              # GPTZeroClient. Cached. Falls back to local SVM if API down
│   │   ├── whatsapp_bot.py         # WhatsApp Business API webhook. Receives → analyze → reply
│   │   └── abuseipdb.py            # check_ip(ip) → abuse_score. Used in domain reputation scoring
│   │
│   ├── schemas/
│   │   ├── url.py                  # URLAnalysisRequest, URLAnalysisResponse, URLFeatures
│   │   ├── email.py                # EmailAnalysisRequest, EmailAnalysisResponse
│   │   ├── voice.py                # VoiceAnalysisResponse, VishingTactic, TranscriptSegment
│   │   ├── crawl.py                # CrawlRequest, CrawlReport, JSThreats, FormThreats
│   │   ├── detection.py            # DetectionEvent — unified schema logged to DB for every detection
│   │   └── feedback.py             # FeedbackRequest, FeedbackResponse
│   │
│   ├── db/
│   │   ├── models.py               # SQLAlchemy ORM: Detection, FeedbackLog, CrawlReport, DomainCache
│   │   ├── session.py              # Async DB session factory. Used via get_db() dependency
│   │   ├── crud.py                 # log_detection(), get_recent_detections(), log_feedback()
│   │   └── migrations/             # Alembic auto-generated files. Run: alembic upgrade head
│   │
│   └── core/
│       ├── logger.py               # Structured JSON logger. Every line: {timestamp, level, event, ms}
│       ├── cache.py                # Redis wrapper. cache.get(key), cache.set(key, value, ttl)
│       ├── rate_limiter.py         # 10 req/min per IP on public endpoints. Returns 429 + Retry-After
│       ├── security.py             # Input sanitization, hash functions, API key validation
│       └── exceptions.py           # ModelNotLoadedError, ExternalAPIError, CrawlerTimeoutError
│
├── models/                         # Trained model files — in .gitignore, stored in MinIO in production
│   ├── url_classifier_v1.pkl       # XGBoost URL classifier ~3MB
│   ├── text_classifier_v1.pkl      # TF-IDF + LR first-pass classifier
│   ├── distilbert_phishing/        # Fine-tuned DistilBERT weights ~250MB
│   ├── vishing_classifier_v1.pkl   # BERT vishing tactic classifier
│   ├── ai_detector_svm_v1.pkl      # SVM fallback for AI-text detection
│   └── .gitkeep
│
├── scripts/
│   ├── train_url_classifier.py     # Load data → extract features → train XGBoost → evaluate → save
│   ├── train_text_classifier.py    # Fine-tunes DistilBERT on email corpus
│   ├── train_vishing_classifier.py # Trains BERT vishing model on call transcript dataset
│   ├── generate_ai_phishing.py     # GPT-4 generates synthetic AI-phishing samples for training data
│   ├── evaluate_models.py          # Runs all models on test sets. Prints confusion matrix, F1, FPR
│   ├── download_datasets.py        # Downloads PhishTank, OpenPhish, Nazario corpus. Run once.
│   └── seed_brand_library.py       # Builds pHash reference from screenshots of 15 brand login pages
│
└── tests/
    ├── conftest.py                 # Fixtures: test client, mock DB, mock Redis, sample phishing URLs
    ├── test_url_classifier.py      # 15 tests: known phishing, known safe, edge cases
    ├── test_api_analyze.py         # Integration tests for all /analyze endpoints
    ├── test_crawler.py             # Crawler tests against local mock malicious pages
    └── test_vishing.py             # Vishing classifier on 10 real transcript samples
```

---

## extension/

> Chrome Extension — Manifest V3, vanilla JS, zero framework overhead

```
extension/
├── manifest.json                   # MV3. Permissions: activeTab, storage, contextMenus, scripting
├── background.js                   # Service Worker. API calls, chrome.storage cache, lifecycle
│
├── content/
│   ├── gmail.js                    # Gmail DOM extractor. Reads subject, body, sender
│   ├── outlook.js                  # Outlook Web DOM extractor
│   ├── link_scanner.js             # Scans all <a href> tags. Hover-to-preview risk. Red/amber/green
│   ├── overlay.js                  # Renders risk badge on email view with confidence score
│   ├── qr_scanner.js               # Context menu 'Scan QR'. Captures image → /qr/decode
│   └── form_watcher.js             # Warns if form action domain differs from page domain
│
├── popup/
│   ├── popup.html                  # Current page score, last 10 scans, Deep Scan btn, dashboard link
│   ├── popup.js                    # Reads chrome.storage, triggers deep scan, opens dashboard
│   └── popup.css                   # Dark theme, consistent with dashboard. Plain CSS, no Tailwind
│
├── utils/
│   ├── api.js                      # All backend API calls. Single place to update API URL
│   ├── storage.js                  # chrome.storage wrapper. get(), set(), getDetectionHistory()
│   └── constants.js                # THREAT_COLORS, CHANNEL_ICONS, API_ENDPOINTS, RISK_THRESHOLDS
│
└── assets/
    ├── icon16.png
    ├── icon48.png
    ├── icon128.png
    └── icons/                      # Channel icons: email, web, whatsapp, voice, qr, sms
```

---

## dashboard/

> React OmniGuard Dashboard — Vite + React + TailwindCSS + Recharts

```
dashboard/
├── package.json                    # react, recharts, react-leaflet, socket.io-client, lucide-react
├── vite.config.js                  # Proxy /api → backend for dev. Build output to dist/
├── tailwind.config.js              # Custom theme: PhishGuard colors, threat severity palette
├── Dockerfile                      # Nginx-served build. Multi-stage: node build → nginx. ~20MB
│
├── src/
│   ├── App.jsx                     # Root. Routing, WebSocket context provider, theme wrapper
│   ├── main.jsx                    # React entry point
│   │
│   ├── components/
│   │   ├── panels/
│   │   │   ├── ThreatFeedPanel.jsx         # Live WebSocket stream. Cards animate in. Color by severity
│   │   │   ├── ThreatScoreRingPanel.jsx    # Recharts donut: phishing/malware/social-eng/safe
│   │   │   ├── ChannelBreakdownPanel.jsx   # 6 mini-panels per channel. Sparkline + threat rate
│   │   │   ├── DeepCrawlPanel.jsx          # Crawled sites table. Expandable: JS threats, screenshots
│   │   │   ├── VoiceAnalyzerPanel.jsx      # Audio upload + transcript + highlighted vishing signals
│   │   │   ├── WhatsAppPanel.jsx           # Message paste + bot QR code + scan history
│   │   │   ├── QRScannerPanel.jsx          # Image upload + decoded URL + threat analysis
│   │   │   ├── AIPhishingPanel.jsx         # AI-generated detections. Perplexity chart, comparisons
│   │   │   ├── GeoThreatMapPanel.jsx       # react-leaflet world map with attack origin heatmap
│   │   │   └── AlertManagementPanel.jsx    # Unresolved alerts. Resolve, escalate, note actions
│   │   │
│   │   └── common/
│   │       ├── ThreatCard.jsx              # Reusable detection card. channel, confidence, timestamp
│   │       ├── ConfidenceMeter.jsx         # SVG circular progress. Color changes by verdict
│   │       ├── SignalPill.jsx              # Small pill badge for risk/safe signals
│   │       ├── ChannelBadge.jsx            # Icon + label for each of the 6 channels
│   │       ├── LoadingSpinner.jsx          # Branded loading state
│   │       └── EmptyState.jsx             # Consistent empty state for panels with no data
│   │
│   ├── hooks/
│   │   ├── useThreatFeed.js        # WebSocket manager. Auto-reconnects. Exposes detections array
│   │   ├── useAnalyze.js           # Calls /analyze endpoints. Returns {loading, result, error}
│   │   └── useDashboardStats.js    # Polls /dashboard/stats every 30s
│   │
│   ├── services/
│   │   ├── api.js                  # Base axios instance. Interceptors, timeout, error normalization
│   │   ├── analyzeService.js       # analyzeURL(), analyzeEmail(), analyzeVoice(), decodeQR()
│   │   └── dashboardService.js     # getStats(), getDetectionHistory(), getAlerts(), submitFeedback()
│   │
│   ├── context/
│   │   ├── WebSocketContext.jsx    # Global WS instance. Prevents duplicate connections
│   │   └── ThemeContext.jsx        # Dark/light toggle. Persists to localStorage
│   │
│   └── constants/
│       ├── threats.js              # THREAT_TYPES, CHANNEL_NAMES, SEVERITY_COLORS, VERDICT_LABELS
│       └── api.js                  # API_BASE_URL, ENDPOINTS map
│
└── public/                         # favicon, og-image, robots.txt
```

---

## ml-training/

> Standalone ML training environment — completely separate from the backend app

```
ml-training/
├── requirements-training.txt       # Training-only: jupyter, matplotlib, seaborn, shap
│
├── notebooks/                      # Exploration only — never used in production
│   ├── 01_url_eda.ipynb            # URL dataset exploration. Feature distribution, class imbalance
│   ├── 02_url_model_selection.ipynb# Compare XGBoost vs RandomForest vs LightGBM
│   ├── 03_email_eda.ipynb          # Email corpus analysis. Length distribution, language breakdown
│   └── 04_vishing_analysis.ipynb   # Transcript dataset. Tactic frequency, false positive review
│
└── data/                           # Never committed to git
    ├── raw/                        # PhishTank CSV, Nazario emails, OpenPhish feed, Enron dataset
    ├── processed/                  # Feature-extracted CSVs ready for model training
    └── .gitkeep
```

---

## whatsapp-bot/

> WhatsApp Business API webhook — deployable as a separate microservice

```
whatsapp-bot/
├── webhook.py                      # Receives messages via Meta webhook. Verifies signature. Forwards to backend
├── bot_replies.py                  # Formats threat results as WhatsApp messages. Emoji + plain English
└── Dockerfile                      # Standalone deployment, independent from main backend
```

---

## docs/

> Everything judges and team members need

```
docs/
├── architecture.md                 # System architecture with ASCII diagrams. How all 6 modules connect
├── api-reference.md                # Every endpoint: method, URL, schemas, example curl commands
├── demo-script.md                  # The exact 7-minute hackathon demo flow. Step by step with timing
├── limitations.md                  # Honest limitations. What the system cannot do
│
├── model-cards/
│   ├── url-classifier.md           # Training data, F1/FPR, feature importance top 10
│   └── vishing-classifier.md       # Tactic categories, per-class accuracy, known gaps
│
└── PhishGuard_OmniGuard_Mega_Document.docx
```

---

## .github/

```
.github/
├── workflows/
│   ├── test.yml                    # Runs pytest on every push. Fails PR if tests don't pass
│   └── deploy.yml                  # Deploys to Railway on merge to main
└── CODEOWNERS                      # Assigns team members as owners of their modules
```

---

## Build Order

> Do not skip this. Wrong order = blocked team members and broken interfaces.

```
1. .cursorrules + .env.example + docker-compose.yml   — Day 0, before any code
2. backend/app/schemas/detection.py                   — The unified detection schema everything else aligns to
3. backend/app/schemas/ (all)                         — Lock all API contracts before building routes
4. backend/app/ml/ (all classifiers)                  — ML inference modules, tested standalone
5. backend/app/api/v1/ (all routes)                   — Wire ML to endpoints
6. backend/app/crawler/ + voice/ + integrations/      — Extended modules
7. extension/ (background.js + content scripts)       — Now that API contracts are stable
8. dashboard/src/services/ + hooks/                   — API wrappers before UI components
9. dashboard/src/components/                          — UI built against real API responses
10. whatsapp-bot/ + docs/                             — Final layer
```

---

## Key Rules

- `backend/app/ml/` does **inference only**. `ml-training/` does **training only**. They never mix.
- Models are `.pkl` files in `backend/models/`. Swap a model without touching API code.
- Every external API call in `integrations/` has a **Redis cache** and a **try/except fallback**. No external API should be able to crash the backend.
- No hardcoded values anywhere. Every config value lives in `config.py` and reads from `.env`.
- No raw SQL. All DB operations go through `db/crud.py`.
- No `print()` in application code. All logging goes through `core/logger.py` as structured JSON.
- The `.cursorrules` file is the most important non-code file in the repo. Set it up before your first prompt.
