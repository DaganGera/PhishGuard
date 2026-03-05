# PhishGuard AI OmniGuard — Implementation Phases

> Designed for vibe coding with Cursor + AntiGravity.
> Each phase ends with a verification checkpoint. Do NOT move to the next phase until the checkpoint passes.
> Paste the phase prompt directly into Cursor Composer or AntiGravity.

---

## How to Use This Document

1. Read the phase objective
2. Copy the **Cursor Prompt** into Composer (Ctrl+I)
3. Review every generated file before running
4. Run the **Verification Commands**
5. Confirm all **Checkpoint Criteria** pass
6. Only then move to the next phase

**Rule:** If a checkpoint fails, fix it in the current phase. Never carry broken code forward.

---

## Pre-Phase: Project Bootstrap

**Before writing a single line of code.**

### Tasks
- [ ] Create GitHub repo: `phishguard-omniguard`
- [ ] Clone to local machine
- [ ] Create folder structure as per `docs/architecture.md`
- [ ] Create `.cursorrules` in root (paste content below)
- [ ] Create `.env.example`
- [ ] Create `.gitignore`
- [ ] Commit: `chore: project scaffold`

### .cursorrules Content (Paste This Exactly)

```
You are a senior security engineer building PhishGuard AI OmniGuard — an enterprise cybersecurity platform detecting threats across 6 channels.

STACK:
- Backend: FastAPI 0.111.0, Python 3.11, async everywhere
- ML: XGBoost for URL, DistilBERT for text, Whisper for STT, BERT for vishing
- Frontend: React 18 + Vite + TailwindCSS + Recharts
- DB: PostgreSQL 15 with SQLAlchemy 2.0 async ORM
- Cache: Redis 7 for all external API responses and rate limiting
- Extension: Chrome Manifest V3, vanilla JS only

CODE STANDARDS — NEVER VIOLATE:
- Every function must have Python type hints
- Every FastAPI endpoint must have Pydantic request + response models
- Every ML inference call must have a 5-second timeout and graceful fallback
- Every external API call must be wrapped in try/except and cached in Redis
- Error responses always return: {"error": str, "code": str, "timestamp": ISO8601}
- Log every detection to PostgreSQL with: channel, threat_type, confidence, input_hash, verdict
- No hardcoded values. All config via os.getenv() through config.py
- No print() statements. Use structured logger from core/logger.py
- No raw SQL. All DB operations through db/crud.py

NAMING CONVENTIONS:
- ML models: models/{module}_v{version}.pkl
- API routes: /api/v1/{resource}
- React components: PascalCase with Panel suffix for dashboard panels
- Python files: snake_case

SECURITY:
- Sanitize all inputs before ML inference
- Hash inputs before logging (never log raw user data)
- Rate limit all public endpoints: 10 req/min per IP
```

### .env.example Content

```
# Backend
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/phishguard
REDIS_URL=redis://localhost:6379
MINIO_URL=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin

# External APIs
VIRUSTOTAL_API_KEY=your_key_here
GPTZERO_API_KEY=your_key_here
ABUSEIPDB_API_KEY=your_key_here
WHATSAPP_TOKEN=your_token_here
WHATSAPP_VERIFY_TOKEN=your_verify_token_here

# App
SECRET_KEY=your_secret_key_here
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Checkpoint: Pre-Phase ✓
- [ ] Repo exists on GitHub
- [ ] Folder structure matches `architecture.md`
- [ ] `.cursorrules` file is in root
- [ ] `.env` is in `.gitignore`
- [ ] First commit pushed

---

## Phase 1 — Backend Foundation

**Goal:** FastAPI running with database, Redis, and health check. No ML yet.

### 1.1 — Config & Core

**Cursor Prompt:**
```
Using the architecture in .cursorrules, create the backend foundation:

1. backend/app/config.py — pydantic-settings Settings class. Fields: DATABASE_URL, REDIS_URL, MINIO_URL, VIRUSTOTAL_API_KEY, GPTZERO_API_KEY, ENVIRONMENT, LOG_LEVEL. All read from env vars.

2. backend/app/core/logger.py — Structured JSON logger using Python logging. Every log line must include: timestamp, level, module, event. Function: get_logger(name: str) -> Logger.

3. backend/app/core/exceptions.py — Custom exceptions: ModelNotLoadedError, ExternalAPIError, CrawlerTimeoutError, InvalidInputError. Each maps to an HTTP status code.

4. backend/app/core/security.py — Functions: sanitize_input(text: str) -> str (strip dangerous chars), hash_input(text: str) -> str (SHA-256 hex), validate_url(url: str) -> bool.

5. backend/app/core/cache.py — Redis cache wrapper. AsyncRedis client. Methods: get(key), set(key, value, ttl=3600), delete(key), exists(key). Returns None on miss, not error.
```

**Verification Commands:**
```bash
cd backend
pip install -r requirements.txt
python -c "from app.config import settings; print(settings.ENVIRONMENT)"
python -c "from app.core.logger import get_logger; log = get_logger('test'); log.info('test')"
python -c "from app.core.cache import CacheClient"
```

**Checkpoint 1.1 ✓**
- [ ] All imports resolve without error
- [ ] Logger outputs valid JSON line
- [ ] Settings reads from .env correctly

---

### 1.2 — Database Layer

**Cursor Prompt:**
```
Create the database layer for PhishGuard:

1. backend/app/db/models.py — SQLAlchemy async ORM models:
   - Detection: id (UUID), channel (str), threat_type (str), confidence (float), verdict (str), input_hash (str), metadata (JSON), created_at (timestamp)
   - FeedbackLog: id, detection_id (FK), user_verdict (str), created_at
   - CrawlReport: id, url (str), js_threats (JSON), form_threats (JSON), redirect_chain (JSON), screenshot_path (str), threat_score (float), created_at
   - DomainCache: domain (str PK), virustotal_score (float), age_days (int), cached_at (timestamp)

2. backend/app/db/session.py — Async SQLAlchemy engine and session factory. AsyncSessionLocal, get_db() dependency.

3. backend/app/db/crud.py — Async CRUD functions:
   - log_detection(db, channel, threat_type, confidence, verdict, input_hash, metadata) -> Detection
   - get_recent_detections(db, limit=50) -> list[Detection]
   - log_feedback(db, detection_id, user_verdict) -> FeedbackLog
   - save_crawl_report(db, url, report_data) -> CrawlReport
   - get_domain_cache(db, domain) -> DomainCache | None
   - upsert_domain_cache(db, domain, vt_score, age_days) -> DomainCache

4. backend/app/schemas/detection.py — Pydantic DetectionEvent schema matching the DB model.
```

**Verification Commands:**
```bash
cd backend
alembic init migrations
alembic revision --autogenerate -m "initial tables"
alembic upgrade head
python -c "from app.db.crud import log_detection; print('CRUD OK')"
```

**Checkpoint 1.2 ✓**
- [ ] `alembic upgrade head` runs with zero errors
- [ ] All 4 tables exist in PostgreSQL
- [ ] CRUD functions importable

---

### 1.3 — FastAPI App & Health Check

**Cursor Prompt:**
```
Create the FastAPI application entry point and health endpoint:

1. backend/app/main.py — FastAPI app factory:
   - Creates FastAPI instance with title, version, docs_url="/docs"
   - CORS middleware allowing localhost and dashboard URL
   - Registers router from api/v1/health.py
   - Startup event: connects to Redis, verifies DB connection, logs "PhishGuard started"
   - Shutdown event: closes DB and Redis connections

2. backend/app/api/v1/health.py — GET /api/v1/health endpoint:
   - Checks DB connection (simple SELECT 1)
   - Checks Redis ping
   - Returns: {"status": "ok", "db": bool, "redis": bool, "models_loaded": {}, "timestamp": ISO}

3. backend/app/dependencies.py — FastAPI dependencies:
   - get_db() — yields async DB session
   - get_redis() — yields Redis client
   - get_settings() — returns settings instance
```

**Verification Commands:**
```bash
cd backend
uvicorn app.main:app --reload --port 8000
# In another terminal:
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/docs
```

**Checkpoint 1.3 ✓**
- [ ] Server starts without errors
- [ ] `/api/v1/health` returns `{"status": "ok"}`
- [ ] `/docs` Swagger UI loads and shows the health endpoint
- [ ] DB and Redis show `true` in health response

---

### 1.4 — Docker Compose

**Cursor Prompt:**
```
Create docker-compose.yml in the project root that starts:
- postgres: image postgres:15, env POSTGRES_DB=phishguard POSTGRES_PASSWORD=password, port 5432, named volume pg_data
- redis: image redis:7-alpine, port 6379
- minio: image minio/minio, port 9000 and 9001, MINIO_ROOT_USER=minioadmin MINIO_ROOT_PASSWORD=minioadmin, command: server /data --console-address ":9001"
- api: build from backend/Dockerfile, depends_on postgres and redis, env from .env file, port 8000, volume mount for models/

Also create backend/Dockerfile:
- Multi-stage: python:3.11-slim builder installs requirements
- Runtime stage copies only what's needed
- CMD: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

**Verification Commands:**
```bash
docker-compose up -d
docker-compose ps
curl http://localhost:8000/api/v1/health
docker-compose logs api --tail=20
```

**Checkpoint 1.4 ✓**
- [ ] `docker-compose up` starts all 4 services without errors
- [ ] Health endpoint responds from inside Docker
- [ ] No restart loops in `docker-compose ps`
- [ ] Commit: `feat: backend foundation + docker`

---

## Phase 2 — URL Classifier (Core ML Module)

**Goal:** XGBoost URL classifier trained, serialized, and served via API.

### 2.1 — Dataset & Feature Engineering

**Cursor Prompt:**
```
Create the URL feature extraction pipeline:

1. backend/scripts/download_datasets.py — Downloads:
   - PhishTank verified phishing feed (CSV from phishtank.com/data/online-valid.csv.bz2)
   - Tranco top 1M domains list (tranco-list.eu/download/latest/full)
   - Saves to ml-training/data/raw/

2. backend/app/ml/feature_extractor.py — URLFeatureExtractor class with method extract(url: str) -> dict[str, float]:
   Extract these 38 features:
   URL Structure (10): url_length, num_dots, num_hyphens, num_underscores, num_slashes, num_at_symbols, num_digits, digit_ratio, has_ip_address (bool), num_subdomains
   Domain (8): domain_length, tld_risk_score (lookup table: .tk=1.0 .ml=0.9 .xyz=0.8 .com=0.1), entropy (Shannon), has_brand_keyword (paypal/amazon/google/microsoft/apple/bank/secure), num_brand_keywords, is_subdomain_of_brand, has_consecutive_hyphens, domain_digit_ratio
   Path/Query (8): path_length, num_path_segments, query_length, num_query_params, has_login_keyword, has_verify_keyword, has_secure_keyword, has_update_keyword
   Protocol (4): is_https (bool), has_port, port_number_risk, redirect_in_url (bool)
   Lexical (8): suspicious_word_count (from list), url_entropy, ratio_special_chars, is_shortened_url, num_redirects_in_path, has_encoded_chars, path_entropy, has_double_slash

3. ml-training/notebooks/01_url_eda.ipynb — Notebook that:
   - Loads raw data
   - Shows class distribution
   - Shows top 10 most discriminative features
   - Shows feature correlation heatmap
```

**Verification Commands:**
```bash
cd backend
python scripts/download_datasets.py
python -c "
from app.ml.feature_extractor import URLFeatureExtractor
fe = URLFeatureExtractor()
features = fe.extract('http://paypa1-verify.tk/login/secure')
print(f'Features extracted: {len(features)}')
print(features)
"
```

**Checkpoint 2.1 ✓**
- [ ] Datasets downloaded to `ml-training/data/raw/`
- [ ] Feature extractor returns exactly 38 features
- [ ] Features for `paypa1-verify.tk` show high `tld_risk_score` and `has_login_keyword`
- [ ] Features for `google.com` show mostly zeros/low values

---

### 2.2 — Model Training

**Cursor Prompt:**
```
Create the URL classifier training script:

backend/scripts/train_url_classifier.py:
- Load PhishTank CSV (label=1) and Tranco top domains (label=0)
- Balance dataset: 50K phishing, 50K legitimate (undersample legitimate)
- Extract features using URLFeatureExtractor for all 100K samples
- Split: 80% train, 10% val, 10% test (stratified)
- Train XGBoost classifier:
  - n_estimators=300, max_depth=6, learning_rate=0.1
  - scale_pos_weight=1 (already balanced)
  - use_label_encoder=False, eval_metric='logloss'
  - Early stopping on validation set (patience=20)
- Evaluate on test set: print accuracy, precision, recall, F1, FPR
- Save model to backend/models/url_classifier_v1.pkl using joblib
- Save feature names list to backend/models/url_feature_names.json
- Print top 10 feature importances

Also create backend/app/ml/url_classifier.py:
- URLClassifier class with:
  - load(model_path: str) -> URLClassifier (classmethod)
  - predict(url: str) -> URLPrediction (dataclass: score, verdict, features, top_signals)
  - Falls back to {"score": 50, "verdict": "UNKNOWN", "features": {}, "top_signals": []} if model not loaded
  - Loads model once, reuses for all predictions
```

**Verification Commands:**
```bash
cd backend
python scripts/train_url_classifier.py
# Should print metrics after training
python -c "
from app.ml.url_classifier import URLClassifier
clf = URLClassifier.load('models/url_classifier_v1.pkl')
result = clf.predict('http://paypa1-verify.tk/login')
print(f'Phishing score: {result.score}')
print(f'Verdict: {result.verdict}')
result2 = clf.predict('https://google.com')
print(f'Google score: {result2.score}')
"
```

**Checkpoint 2.2 ✓**
- [ ] Training completes. F1 ≥ 0.93. FPR ≤ 3%
- [ ] Model file exists at `backend/models/url_classifier_v1.pkl`
- [ ] `paypa1-verify.tk` scores ≥ 70
- [ ] `google.com` scores ≤ 20
- [ ] Classifier handles malformed URLs without crashing

---

### 2.3 — URL Analysis API Endpoint

**Cursor Prompt:**
```
Wire the URL classifier to a FastAPI endpoint:

1. backend/app/integrations/virustotal.py — VirusTotalClient:
   - async check_url(url: str) -> dict | None
   - Caches result in Redis for 3600s with key "vt:{sha256(url)}"
   - Returns None on API error or rate limit (never crashes)
   - Uses VIRUSTOTAL_API_KEY from settings

2. backend/app/integrations/whois_client.py — WHOISClient:
   - async get_domain_age_days(domain: str) -> int | None
   - Uses python-whois library
   - Caches in Redis for 86400s (24hr)
   - Returns None if WHOIS fails

3. backend/app/schemas/url.py — Pydantic models:
   - URLAnalysisRequest: url (HttpUrl)
   - URLAnalysisResponse: url, score (float), verdict (Literal["PHISHING","SUSPICIOUS","SAFE","UNKNOWN"]), threat_type, confidence, top_signals (list[str]), domain_age_days (int|None), virustotal_score (float|None), analysis_ms (int)

4. backend/app/api/v1/analyze.py — POST /api/v1/analyze/url:
   - Validates input with URLAnalysisRequest
   - Runs URLClassifier.predict()
   - In parallel (asyncio.gather): fetch VirusTotal score, fetch WHOIS age
   - Combines ML score + VT score into final verdict
   - Logs detection to DB via crud.log_detection()
   - Returns URLAnalysisResponse
   - Rate limited: 10 req/min per IP

5. Register router in backend/app/main.py
```

**Verification Commands:**
```bash
uvicorn app.main:app --reload
curl -X POST http://localhost:8000/api/v1/analyze/url \
  -H "Content-Type: application/json" \
  -d '{"url": "http://paypa1-verify.tk/login/secure"}'

curl -X POST http://localhost:8000/api/v1/analyze/url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://google.com"}'
```

**Checkpoint 2.3 ✓**
- [ ] Both curl commands return valid JSON matching URLAnalysisResponse schema
- [ ] `paypa1-verify.tk` returns `verdict: "PHISHING"` with score ≥ 70
- [ ] `google.com` returns `verdict: "SAFE"` with score ≤ 20
- [ ] Response includes `analysis_ms` value
- [ ] Detection logged to PostgreSQL (check with `SELECT * FROM detection LIMIT 5;`)
- [ ] Commit: `feat: url classifier + /analyze/url endpoint`

---

## Phase 3 — Text & Email Classifier

**Goal:** Email body analysis with DistilBERT and AI-phishing detection.

### 3.1 — TF-IDF First-Pass Classifier

**Cursor Prompt:**
```
Create the two-stage text classification pipeline:

1. backend/scripts/train_text_classifier.py:
   - Load Nazario phishing corpus + SpamAssassin + Enron emails
   - Stage 1: Train TF-IDF (max_features=50000, ngram_range=(1,2)) + Logistic Regression
   - Save to models/text_classifier_v1.pkl
   - Target: F1 ≥ 0.88 on test set

2. backend/app/ml/text_classifier.py — TextClassifier class:
   - Two-stage predict(text: str) -> TextPrediction
   - Stage 1 (TF-IDF + LR): if confidence > 0.8 or < 0.2, return immediately
   - Stage 2 (DistilBERT): only called for uncertain range 0.2–0.8
   - Loads both models at startup
   - TextPrediction dataclass: score, verdict, threat_type, confidence, used_bert (bool)
```

**Checkpoint 3.1 ✓**
- [ ] Stage 1 model trained. F1 ≥ 0.88
- [ ] Obvious phishing text ("Your account is suspended click here") scores ≥ 80 without DistilBERT
- [ ] Legitimate email text scores ≤ 20

---

### 3.2 — DistilBERT Fine-Tuning

**Cursor Prompt:**
```
Fine-tune DistilBERT for email phishing classification:

backend/scripts/train_distilbert.py:
- Load email dataset (same as 3.1 but text format)
- Base model: distilbert-base-uncased from HuggingFace
- Add classification head (2 classes: phishing / legitimate)
- Training config:
  - epochs=3, batch_size=16, lr=2e-5, warmup_steps=100
  - Max sequence length=512
  - Evaluate every 500 steps
  - Save best checkpoint by F1
- Save final model to backend/models/distilbert_phishing/
- Report: accuracy, F1, confusion matrix on test set

Update backend/app/ml/text_classifier.py to load DistilBERT from models/distilbert_phishing/ and use it in Stage 2.
```

**Checkpoint 3.2 ✓**
- [ ] Fine-tuning completes. Accuracy ≥ 92%
- [ ] `models/distilbert_phishing/` directory exists with config.json and model weights
- [ ] Stage 2 only activates for uncertain inputs (verify with a clearly phishing and clearly safe email)

---

### 3.3 — AI Content Detector

**Cursor Prompt:**
```
Create the AI-generated content detection module:

backend/app/ml/ai_detector.py — AIContentDetector class:
- Primary: async detect_via_gptzero(text: str) -> dict — calls GPTZero API, returns {ai_probability, perplexity, burstiness}. Cached in Redis 1hr.
- Fallback: detect_via_svm(text: str) -> dict — local SVM using stylometric features:
  * avg_sentence_length, sentence_length_variance (burstiness proxy)
  * avg_word_length, type_token_ratio (lexical diversity)
  * punctuation_density, function_word_ratio
  * Returns {ai_probability (float), method: "svm"}
- predict(text: str) -> AIPrediction:
  * Tries GPTZero first
  * Falls back to SVM on API error
  * Returns {ai_probability, is_ai_generated (bool, threshold=0.75), method, perplexity}

Train the SVM fallback:
backend/scripts/train_ai_detector.py:
- Load Enron emails as human samples
- Generate 2K synthetic AI phishing emails using backend/scripts/generate_ai_phishing.py (prompt GPT-4)
- Extract stylometric features for all samples
- Train SVM (RBF kernel, C=1.0)
- Save to models/ai_detector_svm_v1.pkl
```

**Checkpoint 3.3 ✓**
- [ ] GPTZero API call works and returns valid response
- [ ] SVM fallback activates when GPTZero unavailable
- [ ] Clearly AI-generated text (perfectly uniform sentences, no errors) scores ≥ 0.75
- [ ] Real human-written email scores ≤ 0.4

---

### 3.4 — Email Analysis Endpoint

**Cursor Prompt:**
```
Create the email analysis endpoint:

1. backend/app/schemas/email.py:
   - EmailAnalysisRequest: subject (str), body (str), sender_email (str | None)
   - EmailAnalysisResponse: score, verdict, threat_type, confidence, ai_generated_probability, is_ai_generated, extracted_urls (list[str]), url_scores (list[URLAnalysisResponse]), top_signals, recommendation, analysis_ms

2. backend/app/api/v1/analyze.py — add POST /api/v1/analyze/email:
   - Validate with EmailAnalysisRequest
   - Run TextClassifier on subject + body
   - Run AIContentDetector on body
   - Extract all URLs from body (regex)
   - Analyze top 3 URLs via URL classifier (parallel)
   - Combine all signals into final verdict
   - Log detection to DB
   - Return EmailAnalysisResponse
```

**Verification Commands:**
```bash
curl -X POST http://localhost:8000/api/v1/analyze/email \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Urgent: Your PayPal account has been suspended",
    "body": "Dear customer, your account shows suspicious activity. Click here immediately to verify: http://paypa1-verify.tk/login",
    "sender_email": "security@paypa1-verify.tk"
  }'
```

**Checkpoint 3.4 ✓**
- [ ] Endpoint returns valid EmailAnalysisResponse
- [ ] `ai_generated_probability` field present in response
- [ ] `extracted_urls` shows the paypa1 URL
- [ ] `url_scores` shows analysis for that URL
- [ ] Commit: `feat: email + AI-phishing classifier`

---

## Phase 4 — Deep Web Crawler Agent

**Goal:** Playwright-based crawler that enters a website and detects malware/threats.

### 4.1 — Crawler Foundation

**Cursor Prompt:**
```
Create the Deep Web Crawler Agent:

1. backend/app/crawler/agent.py — CrawlerAgent class:
   - async crawl(url: str, timeout_s: int = 10) -> CrawlReport
   - Uses Playwright async API with chromium
   - Launches browser with: headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"]
   - Navigation timeout: timeout_s * 1000 ms
   - On completion: calls all analyzers and combines into CrawlReport
   - Hard timeout enforced via asyncio.wait_for

2. backend/app/crawler/network_interceptor.py:
   - Intercepts all page requests via page.on("request")
   - Records: all domains contacted, XHR/fetch calls, any calls made AFTER form interaction
   - Returns NetworkThreats: external_domains (list), suspicious_xhr (list), data_exfil_signals (list)

3. backend/app/crawler/redirect_follower.py:
   - Captures response chain via page.on("response")
   - Records all redirect hops with status codes and final URL
   - Flags chains > 3 hops
   - Flags transitions: https → http (SSL stripping signal)
   - Returns RedirectChain: hops (list[dict]), is_suspicious (bool), reason (str)

4. backend/app/crawler/js_analyzer.py:
   - Extracts all script src URLs and inline scripts via page.evaluate()
   - Checks for: eval() with encoded strings, atob() calls, document.write() with external URLs
   - Checks for known crypto miner signatures (coinhive, cryptonight, wasm crypto patterns)
   - Checks for keylogger patterns: addEventListener("keydown"/"keypress") + XMLHttpRequest/fetch
   - Returns JSThreats: eval_obfuscation (bool), crypto_miner (bool), keylogger_detected (bool), suspicious_scripts (list[str])

5. backend/app/crawler/form_analyzer.py:
   - Finds all <form> elements via page.query_selector_all("form")
   - Checks: form action domain vs page domain
   - Checks: password input fields present
   - Checks: hidden fields collecting sensitive data
   - Returns FormThreats: credential_harvesting (bool), suspicious_forms (list[dict])
```

**Checkpoint 4.1 ✓**
- [ ] `playwright install chromium` runs successfully
- [ ] CrawlerAgent can navigate to `http://example.com` without error
- [ ] All 4 analyzers return their dataclasses without crashing
- [ ] 10-second hard timeout works (test with a slow/hanging URL)

---

### 4.2 — Screenshot & Visual Similarity

**Cursor Prompt:**
```
Add screenshot and visual similarity to the crawler:

1. backend/app/crawler/screenshot_taker.py:
   - async take(page, url: str) -> str — takes full-page screenshot
   - Saves to MinIO bucket "screenshots" with key "{sha256(url)}.png"
   - Returns MinIO object path

2. backend/app/ml/visual_similarity.py — VisualSimilarityChecker:
   - Maintains reference pHash library for 15 brands: Google, Microsoft, PayPal, Apple, Amazon, Facebook, LinkedIn, Twitter, HDFC Bank, SBI, ICICI, Citibank, Chase, Netflix, Dropbox
   - compare(screenshot_path: str) -> VisualMatch: matched_brand (str|None), similarity_score (float 0-1), is_suspicious (bool)
   - Uses imagehash.phash() for comparison, threshold 0.85 for match

3. backend/scripts/seed_brand_library.py:
   - Takes screenshot of official login pages for all 15 brands
   - Computes pHash for each
   - Saves to models/brand_hashes.json

Update CrawlerAgent to call ScreenshotTaker and VisualSimilarityChecker after page load.
```

**Checkpoint 4.2 ✓**
- [ ] Screenshot saved to MinIO for crawled URL
- [ ] Brand library JSON has 15 entries
- [ ] Screenshot of fake PayPal page returns `matched_brand: "paypal"` with high similarity

---

### 4.3 — Crawler API Endpoint

**Cursor Prompt:**
```
Create the crawl endpoint and schema:

1. backend/app/schemas/crawl.py:
   - CrawlRequest: url (HttpUrl)
   - CrawlReport: url, threat_score (float), js_threats (JSThreats), form_threats (FormThreats), network_threats (NetworkThreats), redirect_chain (RedirectChain), visual_match (VisualMatch|None), screenshot_url (str|None), threats_found (list[str]), crawl_duration_ms (int)

2. backend/app/api/v1/crawl.py — POST /api/v1/crawl/site:
   - Validate: reject non-http/https URLs
   - Run URLClassifier first — if score < 30, skip crawl and return early
   - Run CrawlerAgent with 10s timeout
   - Save CrawlReport to DB
   - Return full CrawlReport
   - Rate limit: 2 req/min per IP (crawling is expensive)

3. Register crawler router in main.py
```

**Verification Commands:**
```bash
curl -X POST http://localhost:8000/api/v1/crawl/site \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

**Checkpoint 4.3 ✓**
- [ ] Endpoint returns CrawlReport with all fields
- [ ] `crawl_duration_ms` present and < 10000
- [ ] CrawlReport saved to DB
- [ ] Crawler correctly skips low-risk URLs (score < 30)
- [ ] Commit: `feat: deep web crawler agent`

---

## Phase 5 — Voice & QR Modules

**Goal:** Vishing detection from audio + QR code threat analysis.

### 5.1 — Voice Transcription & Vishing Analysis

**Cursor Prompt:**
```
Create the voice analysis pipeline:

1. backend/app/voice/audio_processor.py — AudioProcessor:
   - validate_format(file_path: str) -> bool — accepts MP3, WAV, M4A, max 25MB
   - convert_to_whisper_format(file_path: str) -> str — converts to WAV 16kHz mono using pydub
   - Saves processed file to MinIO bucket "audio"

2. backend/app/voice/transcriber.py — WhisperTranscriber:
   - Loads whisper model "base" (balance of speed/accuracy for demo, upgrade to "large" for production)
   - transcribe(audio_path: str) -> TranscriptResult: {text, language, segments: [{start, end, text}]}
   - Runs synchronously (CPU), wrapped in asyncio.run_in_executor

3. backend/app/ml/vishing_classifier.py — VishingClassifier:
   - Loads fine-tuned BERT model from models/vishing_classifier_v1/
   - analyze_transcript(transcript: str) -> VishingAnalysis:
     * score (float 0-100)
     * verdict: VISHING | SUSPICIOUS | SAFE
     * tactics_detected (list[str]) — from: False Urgency, False Authority, OTP Request, Fear Induction, Gift Scam, Secrecy Request
     * impersonated_entity (str|None) — detected brand/agency name
     * highlighted_segments (list[{text, tactic, confidence}])

4. backend/app/schemas/voice.py — request/response schemas

5. backend/app/api/v1/voice.py — POST /api/v1/voice/analyze:
   - Accepts multipart file upload (UploadFile)
   - Validates format, processes audio, transcribes, analyzes
   - Returns full VoiceAnalysisResponse
```

**Verification Commands:**
```bash
# Download a test audio file or use your own recording
curl -X POST http://localhost:8000/api/v1/voice/analyze \
  -F "file=@test_call.mp3"
```

**Checkpoint 5.1 ✓**
- [ ] Audio upload accepted and transcribed
- [ ] Transcript returned with timestamps
- [ ] Vishing tactics detected in a fake vishing script
- [ ] Legitimate call returns `verdict: "SAFE"`

---

### 5.2 — QR Code Decoder

**Cursor Prompt:**
```
Create the QR analysis pipeline:

1. backend/app/api/v1/qr.py — POST /api/v1/qr/decode:
   - Accepts image upload (UploadFile: PNG, JPG, WEBP)
   - Decodes QR using pyzbar + OpenCV
   - If decoded content is a URL: runs full URL analysis via url_classifier
   - If decoded score > 50: triggers crawl endpoint (async, non-blocking)
   - Returns QRAnalysisResponse: decoded_content, content_type (url/phone/text), url_analysis (URLAnalysisResponse|None), threat_score, verdict, recommendation

2. backend/app/schemas/qr.py — QRDecodeRequest, QRAnalysisResponse schemas
```

**Checkpoint 5.2 ✓**
- [ ] QR image with embedded URL decoded correctly
- [ ] Decoded URL sent through URL classifier
- [ ] Malicious QR URL returns PHISHING verdict
- [ ] Commit: `feat: voice vishing + QR decoder`

---

## Phase 6 — WhatsApp Bot

**Goal:** Forward-to-scan WhatsApp bot using Meta Business API sandbox.

### 6.1 — WhatsApp Webhook

**Cursor Prompt:**
```
Create the WhatsApp integration:

1. whatsapp-bot/webhook.py — FastAPI app (separate from main backend):
   - GET /webhook — Meta webhook verification (checks hub.verify_token vs env var)
   - POST /webhook — Receives message events from Meta
     * Extracts message text and sender phone number
     * Calls main backend POST /api/v1/analyze/text with the message
     * Formats the threat analysis as a WhatsApp reply
     * Sends reply via WhatsApp Cloud API

2. whatsapp-bot/bot_replies.py — Reply formatter:
   - format_reply(analysis_result: dict) -> str
   - Returns human-readable WhatsApp message:
     * PHISHING: "⚠ THREAT DETECTED\n\n[threat_type]\nConfidence: [X]%\n\nDO NOT click any links.\n[recommendation]"
     * SUSPICIOUS: "⚡ SUSPICIOUS MESSAGE\n\nBe cautious. [explanation]\n\nRecommendation: [recommendation]"
     * SAFE: "✓ Looks Safe\n\nNo threats detected. Stay alert."

3. Add POST /api/v1/analyze/text endpoint to main backend (if not yet):
   - Input: {text: str, channel: str = "whatsapp"}
   - Runs social engineering classifier + URL extraction + URL analysis
   - Returns unified threat response
```

**Verification:**
- [ ] Set up Meta Developer account and create WhatsApp Business API sandbox
- [ ] Configure webhook URL (use ngrok for local testing: `ngrok http 5000`)
- [ ] Send test message to bot number — receive verdict reply

**Checkpoint 6.1 ✓**
- [ ] Meta webhook verification passes (GET request returns hub.challenge)
- [ ] Forwarded message receives a reply from the bot within 10 seconds
- [ ] Reply is human-readable, not raw JSON
- [ ] Commit: `feat: whatsapp bot integration`

---

## Phase 7 — Chrome Extension Upgrade

**Goal:** Upgrade existing extension from regex to ML-backed API calls.

### 7.1 — Background Service Worker

**Cursor Prompt:**
```
Rewrite the Chrome extension background.js as a Manifest V3 service worker:

1. extension/background.js:
   - Listen for messages from content scripts: {type: "ANALYZE_URL", url} and {type: "ANALYZE_EMAIL", subject, body, sender}
   - For ANALYZE_URL: call POST /api/v1/analyze/url, cache result in chrome.storage.local with 30min TTL
   - For ANALYZE_EMAIL: call POST /api/v1/analyze/email
   - For ANALYZE_QR: call POST /api/v1/qr/decode with image data
   - Send result back to content script via chrome.tabs.sendMessage
   - Handle fetch errors gracefully (return {verdict: "UNKNOWN"} on failure)

2. extension/utils/api.js:
   - API_BASE_URL read from chrome.storage.sync (configurable by user)
   - analyzeURL(url), analyzeEmail(data), decodeQR(imageData) functions
   - All with 8-second timeout via AbortController

3. extension/utils/constants.js:
   - THREAT_COLORS: {PHISHING: "#ef4444", SUSPICIOUS: "#f97316", SAFE: "#22c55e", UNKNOWN: "#94a3b8"}
   - RISK_THRESHOLDS: {HIGH: 70, MEDIUM: 40, LOW: 20}
```

**Checkpoint 7.1 ✓**
- [ ] Extension loads in Chrome without errors (`chrome://extensions`)
- [ ] Background service worker visible in DevTools
- [ ] `chrome.storage` caching works for repeated URLs

---

### 7.2 — Content Scripts

**Cursor Prompt:**
```
Create the content scripts for PhishGuard extension:

1. extension/content/link_scanner.js:
   - On DOMContentLoaded: find all <a href> tags
   - For each unique domain (max 20 per page): send ANALYZE_URL message to background
   - On result: add colored dot indicator next to each link
   - On hover: show tooltip with score and threat type
   - MutationObserver to catch dynamically added links

2. extension/content/overlay.js:
   - showThreatBadge(result): injects a fixed-position badge in top-right corner
   - Badge shows: verdict icon, confidence %, threat type, "Mark as Wrong" button
   - "Mark as Wrong" sends feedback to POST /api/v1/feedback
   - Animates in with CSS transition, dismissible

3. extension/content/gmail.js:
   - Detects Gmail page via URL pattern
   - MutationObserver watches for email open events (DOM changes in .adn .ads selector)
   - Extracts subject (.hP), body (.a3s), sender (.gD)
   - Sends ANALYZE_EMAIL message to background
   - On result: calls overlay.js showThreatBadge()

4. extension/content/qr_scanner.js:
   - Adds context menu item "Scan QR with PhishGuard" for image elements
   - On click: converts img element to base64 via canvas
   - Sends ANALYZE_QR message to background
   - Shows result in overlay
```

**Checkpoint 7.2 ✓**
- [ ] Open Gmail — extension scans first email automatically
- [ ] Threat badge appears on a staged phishing email
- [ ] Right-click a QR code image → context menu item appears
- [ ] Link hovering shows risk tooltips on a webpage

---

### 7.3 — Extension Popup

**Cursor Prompt:**
```
Create the extension popup UI:

extension/popup/popup.html + popup.js + popup.css:
- Header: PhishGuard shield icon + "OmniGuard" text
- Current page section: Shows risk score for active tab URL (loads from chrome.storage cache)
- "Deep Scan This Site" button: sends CRAWL_SITE message to background → opens dashboard crawl panel
- Scan History: last 10 detections from chrome.storage, each with verdict color, URL preview, time ago
- Footer: "Open Dashboard" link + settings gear icon
- Dark theme. Consistent with dashboard colors.
- Width: 380px. No scrollbar.
```

**Checkpoint 7.3 ✓**
- [ ] Popup opens at 380px width
- [ ] Current page score loads from cache or fetches fresh
- [ ] Scan history shows last 10 correctly
- [ ] "Open Dashboard" opens dashboard URL
- [ ] Commit: `feat: chrome extension upgraded`

---

## Phase 8 — React Dashboard

**Goal:** Full OmniGuard dashboard with real-time WebSocket feed and all panels.

### 8.1 — Dashboard Foundation & WebSocket

**Cursor Prompt:**
```
Scaffold the React OmniGuard dashboard:

1. Create dashboard/ with Vite + React + TailwindCSS:
   npx create-vite@latest dashboard --template react
   cd dashboard && npm install recharts react-leaflet leaflet socket.io-client lucide-react axios

2. dashboard/tailwind.config.js — custom theme:
   colors: {
     threat: { phishing: "#ef4444", suspicious: "#f97316", safe: "#22c55e", unknown: "#94a3b8" }
     surface: { 50: "#f8fafc", 100: "#0f172a", 200: "#1e293b", 300: "#334155" }
   }

3. dashboard/src/context/WebSocketContext.jsx:
   - Creates single WebSocket to ws://localhost:8000/ws/feed
   - Auto-reconnects with exponential backoff on disconnect
   - Exposes: {detections, connectionStatus, lastEvent}
   - Prevents duplicate connections when multiple panels mount

4. dashboard/src/hooks/useThreatFeed.js:
   - Consumes WebSocketContext
   - Returns {detections, isConnected, stats}
   - Keeps max 100 detections in state

5. dashboard/src/App.jsx:
   - Sidebar navigation: Feed, Crawl, Voice, WhatsApp, QR, AI Phishing, Alerts
   - Wraps everything in WebSocketContext.Provider
   - Renders selected panel in main content area
```

**Checkpoint 8.1 ✓**
- [ ] `npm run dev` starts without errors
- [ ] WebSocket connects to backend (check Network tab in DevTools)
- [ ] Sidebar navigation works
- [ ] No console errors

---

### 8.2 — WebSocket Backend Endpoint

**Cursor Prompt:**
```
Add WebSocket endpoint to FastAPI backend:

backend/app/api/v1/dashboard.py:
- WebSocket /ws/feed:
  * Accept connection, store in active connections set
  * On detection logged anywhere (URL, email, voice, etc): broadcast to all connected clients
  * Ping every 30s to keep connection alive
  * Remove dead connections on send error
- GET /api/v1/dashboard/stats:
  * Returns: total_detections_24h, detections_by_channel (dict), detections_by_verdict (dict), top_threats (list), active_connections (int)
- Modify crud.log_detection to broadcast via WebSocket after DB insert

Register in main.py
```

**Checkpoint 8.2 ✓**
- [ ] Open `ws://localhost:8000/ws/feed` in WebSocket tester (wscat or Postman)
- [ ] Trigger a URL analysis — message appears in WebSocket within 1 second
- [ ] `/api/v1/dashboard/stats` returns valid JSON

---

### 8.3 — Core Dashboard Panels

**Cursor Prompt:**
```
Build the core dashboard panels:

1. dashboard/src/components/panels/ThreatFeedPanel.jsx:
   - Consumes useThreatFeed hook
   - Renders ThreatCard for each detection
   - New cards animate in from top with CSS transition
   - Filter buttons: All / Phishing / Suspicious / Safe / by Channel
   - Shows connection status indicator (green dot = connected)

2. dashboard/src/components/common/ThreatCard.jsx:
   - Props: channel, threat_type, confidence, verdict, timestamp, input_preview
   - Left border color = verdict color (red/orange/green/gray)
   - Channel icon from ChannelBadge component
   - Confidence shown as percentage
   - Timestamp as "X seconds ago"
   - "Feedback" button (thumbs up/down)

3. dashboard/src/components/panels/ThreatScoreRingPanel.jsx:
   - Recharts PieChart with innerRadius showing phishing/suspicious/safe split
   - Color-coded legend
   - "Last 24 hours" subtitle
   - Updates when new detections arrive

4. dashboard/src/components/panels/ChannelBreakdownPanel.jsx:
   - 6-cell grid, one per channel (Email, Web, WhatsApp, Voice, QR, SMS)
   - Each shows: channel name, icon, threat count, safe count, threat rate %
```

**Checkpoint 8.3 ✓**
- [ ] Trigger URL analyses via curl — cards appear on dashboard in real time
- [ ] Donut chart updates with each new detection
- [ ] Channel breakdown shows correct counts per channel
- [ ] Confidence percentage displays correctly

---

### 8.4 — Specialized Panels

**Cursor Prompt:**
```
Build the specialized detection panels:

1. dashboard/src/components/panels/VoiceAnalyzerPanel.jsx:
   - File upload dropzone (drag + click)
   - Upload progress indicator
   - Transcript viewer: scrollable text with vishing signal spans highlighted in red/orange
   - Tactic badges below transcript
   - Vishing score ring

2. dashboard/src/components/panels/QRScannerPanel.jsx:
   - Image dropzone
   - Shows decoded URL after scan
   - URL threat analysis result below
   - "Deep Scan" button that triggers crawler

3. dashboard/src/components/panels/WhatsAppPanel.jsx:
   - Textarea: paste suspicious message
   - "Analyze" button
   - Result card with threat type, signals, recommendation
   - WhatsApp bot QR code section: shows QR to add the bot (static image)

4. dashboard/src/components/panels/DeepCrawlPanel.jsx:
   - URL input + "Crawl Site" button
   - Loading state with step indicators: "Navigating... Executing JS... Analyzing forms..."
   - Result sections: JS Threats, Form Threats, Network Threats, Redirect Chain
   - Screenshot thumbnail (click to expand)

5. dashboard/src/components/panels/AIPhishingPanel.jsx:
   - Shows detections where is_ai_generated = true
   - For each: perplexity score bar, burstiness explanation, AI probability ring
   - "Why AI?" explanation in plain English
```

**Checkpoint 8.4 ✓**
- [ ] Upload a voice recording — transcript appears with highlighted signals
- [ ] Paste a WhatsApp scam message — threat result appears
- [ ] Trigger a site crawl — step-by-step loading then results
- [ ] QR code scanning works end-to-end in panel

---

### 8.5 — Geographic Map & Alerts

**Cursor Prompt:**
```
Add the final dashboard panels:

1. dashboard/src/components/panels/GeoThreatMapPanel.jsx:
   - React-Leaflet map centered on world view
   - Circle markers for each detection with known geographic origin
   - For demo: use IP geolocation if available in detection metadata, else use simulated data
   - Marker color = verdict color. Click marker = detection detail popup.

2. dashboard/src/components/panels/AlertManagementPanel.jsx:
   - Table of unresolved high-confidence (>80%) phishing detections
   - Columns: time, channel, threat_type, confidence, input_preview, status
   - Action buttons: Resolve, Escalate (marks severity), Add Note
   - Filter by: channel, status, time range

3. dashboard/src/services/dashboardService.js — all API calls:
   - getStats(), getDetectionHistory(limit, offset), getAlerts(), submitFeedback(detection_id, verdict), triggerCrawl(url)
```

**Checkpoint 8.5 ✓**
- [ ] Map renders without errors (Leaflet CSS loaded)
- [ ] Alert table shows high-confidence detections
- [ ] Resolve action updates the row status
- [ ] Commit: `feat: full dashboard with all panels`

---

## Phase 9 — SMS Simulator

**Goal:** Pre-scripted SMS feed that demos breadth without fake integration claims.

### 9.1 — Simulator Engine

**Cursor Prompt:**
```
Create the SMS demo simulator:

1. backend/app/api/v1/simulate.py — WebSocket /ws/sms-simulator:
   - Reads from a JSON script file: backend/data/sms_demo_script.json
   - Every 8-15 seconds (randomized): picks next scripted SMS, runs it through /analyze/text
   - Broadcasts real analysis result to connected dashboard clients
   - Loops after completing all 30 scripts
   - Adds "channel": "sms", "simulated": true to each event

2. Create backend/data/sms_demo_script.json with 30 pre-written SMS messages:
   - 10 phishing (fake bank KYC, delivery scam, fake OTP, lottery win, fake government scheme)
   - 10 suspicious (borderline messages, shortened URLs)
   - 10 safe (real delivery notifications, bank alerts, OTP from known services)

3. Add "DEMO MODE - Simulated SMS Feed" banner to the SMS section in dashboard
```

**Checkpoint 9.1 ✓**
- [ ] SMS feed starts streaming in dashboard
- [ ] "DEMO MODE" label visible on SMS panel
- [ ] Real ML analysis running on each scripted message (not hardcoded verdicts)
- [ ] Mix of phishing/suspicious/safe appears over time
- [ ] Commit: `feat: SMS demo simulator`

---

## Phase 10 — Integration, Polish & Demo Prep

**Goal:** Everything works end-to-end. Zero crashes. Demo-ready.

### 10.1 — End-to-End Integration Test

**Tasks — no new features, only fixing:**
- [ ] Run full demo script manually (all 6 demo scenes from `docs/demo-script.md`)
- [ ] Fix every broken connection between components
- [ ] Verify all 9 API endpoints respond correctly
- [ ] Verify WebSocket delivers events to dashboard for every channel
- [ ] Verify extension shows overlay on Gmail phishing email
- [ ] Verify WhatsApp bot replies within 10 seconds
- [ ] Verify QR right-click works in extension
- [ ] Verify voice upload gives transcript + vishing analysis

**Checkpoint 10.1 ✓**
- [ ] All 9 endpoints return correct responses
- [ ] Dashboard receives events from all channels in real time
- [ ] All 6 demo scenes execute without errors or crashes

---

### 10.2 — Performance & Reliability

**Cursor Prompt:**
```
Add reliability improvements:

1. In backend/app/main.py startup: pre-load all ML models and store in app.state. Log each model's load time.

2. In backend/app/ml/url_classifier.py: add warmup() method that runs 10 dummy predictions after load to ensure JIT compilation is done.

3. Add model loading status to /api/v1/health response: "models_loaded": {"url_classifier": bool, "text_classifier": bool, "vishing": bool, "ai_detector": bool}

4. In extension/background.js: add fallback rule set — if backend unreachable within 3 seconds, run local heuristic check using top 20 phishing URL patterns. Return verdict with note "offline mode".

5. In dashboard: add connection status banner at top — "LIVE" green when WebSocket connected, "RECONNECTING" amber when disconnected.
```

**Checkpoint 10.2 ✓**
- [ ] Cold start (after docker-compose up) serves first request within 5 seconds
- [ ] All models show `true` in health endpoint
- [ ] Extension shows offline mode message if backend killed
- [ ] Dashboard shows LIVE/RECONNECTING status

---

### 10.3 — UI Polish

**Tasks:**
- [ ] Consistent color scheme across extension, dashboard, and bot replies
- [ ] All loading states covered (no blank panels)
- [ ] All error states handled (network error message shown, not blank/crash)
- [ ] Mobile-responsive dashboard layout (at least readable on tablet)
- [ ] Favicon and page title set
- [ ] Extension popup has correct 128x128 icon (not placeholder)
- [ ] Demo data pre-loaded in dashboard history so it doesn't look empty on first load

**Checkpoint 10.3 ✓**
- [ ] No blank panels anywhere in the dashboard
- [ ] No unhandled JavaScript errors in browser console
- [ ] Dashboard looks professional at 1920×1080 and 1280×800

---

### 10.4 — Deployment

**Cursor Prompt:**
```
Prepare production deployment:

1. Create Railway deployment config (railway.json):
   - Backend service: build from backend/Dockerfile, port 8000
   - Dashboard service: build from dashboard/Dockerfile, port 80

2. Update dashboard/src/services/api.js:
   - API_BASE_URL reads from VITE_API_URL env var (fallback to localhost:8000)
   - WebSocket URL reads from VITE_WS_URL env var

3. Create backend/Dockerfile.prod:
   - Uses gunicorn + uvicorn workers: gunicorn app.main:app -w 2 -k uvicorn.workers.UvicornWorker

4. Add GitHub Actions workflow .github/workflows/test.yml:
   - On push: install deps, run pytest tests/, fail if any test fails
```

**Verification:**
```bash
docker-compose -f docker-compose.yml build
docker-compose up
# Test all endpoints against containerized version
python -m pytest backend/tests/ -v
```

**Checkpoint 10.4 ✓**
- [ ] `docker-compose up` starts everything cleanly from scratch
- [ ] All pytest tests pass
- [ ] Backend accessible on Railway URL
- [ ] Dashboard accessible on Railway URL
- [ ] Extension pointing to Railway backend URL works
- [ ] Commit: `feat: production deployment config`

---

## Phase 11 — Hackathon Day

> Code is frozen from Phase 10. This phase is operations only.

### Hour 0–2: Setup
- [ ] `docker-compose up` on demo machine — verify all services healthy
- [ ] Load demo Gmail account with pre-staged phishing emails
- [ ] Confirm WhatsApp bot is live and responding
- [ ] Print physical QR code prop for demo Scene 3
- [ ] Prepare vishing call recording (MP3) for demo Scene 5
- [ ] Open dashboard on second monitor
- [ ] Record backup demo video (screen recording of full 7-minute flow)

### Hour 2–18: Buffer
- [ ] Fix any environment issues on the competition machine
- [ ] Rehearse demo ×3 with timer
- [ ] Prepare judge Q&A answers (reference `docs/limitations.md`)
- [ ] Finalize slide deck (max 5 slides: problem, solution, architecture, demo, roadmap)

### Hour 18–22: Final Rehearsal
- [ ] Full end-to-end demo rehearsal ×3
- [ ] Time it — must be ≤ 7 minutes
- [ ] Every team member knows which part they own

### Hour 22–24: Freeze
- [ ] No code changes after hour 22
- [ ] All team members know the judge Q&A answers cold
- [ ] Backup video ready as fallback

---

## Summary: What Gets Built vs Simulated

| Module | Status | Notes |
|---|---|---|
| URL Classifier | BUILT | Real XGBoost model |
| Email Classifier | BUILT | DistilBERT + TF-IDF |
| AI-Phishing Detector | BUILT | GPTZero + SVM fallback |
| Deep Web Crawler | BUILT | Playwright sandboxed |
| Voice Vishing | BUILT | Whisper + BERT |
| WhatsApp Bot | BUILT | Meta Business API |
| QR Scanner | BUILT | pyzbar + OpenCV |
| Chrome Extension | BUILT | MV3 upgraded |
| React Dashboard | BUILT | All 10 panels |
| SMS Detection | SIMULATED | Demo script feed — labelled honestly |
| Real-time call intercept | NOT BUILT | Legal/technical constraint — explicitly noted |
| Personal WhatsApp intercept | NOT BUILT | E2E encryption constraint — explicitly noted |
