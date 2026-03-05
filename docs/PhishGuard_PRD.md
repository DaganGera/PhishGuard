# PhishGuard AI OmniGuard — Product Requirements Document (PRD)

> Version 2.0 · Smartathon 2025 · Status: Active Development

---

## 1. Product Overview

**Product Name:** PhishGuard AI OmniGuard  
**Type:** Enterprise Cyber Threat Detection & Prevention Platform  
**Tagline:** Detect threats across every channel. Before damage is done.

### 1.1 Problem

Cyberattacks in 2025 don't come from one channel. A single attack campaign combines phishing emails, WhatsApp messages, vishing phone calls, and malicious QR codes. Existing tools protect one channel at a time. Users are left unprotected on all others.

Worse: AI-generated phishing content is now indistinguishable from legitimate communication by traditional rule-based filters.

### 1.2 Solution

PhishGuard AI OmniGuard is a unified, real-time cyber threat detection platform powered by ML. It monitors 6 attack channels simultaneously, uses active website crawling to detect malware beyond what URL scanning can find, and is the only solution that detects AI-generated phishing content as a distinct threat class.

### 1.3 Target Users

| Segment | Use Case |
|---|---|
| Individual users | Personal protection via Chrome extension and WhatsApp bot |
| SMBs | Protecting employees from phishing and BEC attacks |
| Enterprise / SOC teams | Unified threat dashboard, SIEM integration, alert management |
| Government organizations | High-value target protection, vishing detection, compliance |

### 1.4 Success Metrics (Hackathon)

- URL classifier: F1 score ≥ 0.95, False Positive Rate ≤ 2%
- Email classifier: Accuracy ≥ 92%
- Vishing classifier: Accuracy ≥ 88%
- API response time: ≤ 300ms for URL analysis, ≤ 800ms for email
- Live demo: All 6 channels demonstrably working end-to-end
- Zero crashes during the 7-minute demo

---

## 2. Features & Requirements

### 2.1 Core Detection Channels

#### Channel 1 — URL & Domain Analysis
- **FR-01:** System SHALL analyze any URL and return a phishing score (0–100)
- **FR-02:** System SHALL extract 38 structural features from the URL without external API dependency
- **FR-03:** System SHALL check domain reputation via VirusTotal API with Redis caching
- **FR-04:** System SHALL check domain age via WHOIS lookup
- **FR-05:** System SHALL detect lookalike domains (paypa1.com, amaz0n.com) via character substitution detection
- **FR-06:** System SHALL return response in ≤ 300ms including external API calls (with cache hit)
- **FR-07:** System SHALL function with degraded accuracy if external APIs are unavailable (graceful fallback)

#### Channel 2 — Email Analysis
- **FR-08:** System SHALL analyze email subject and body text for phishing indicators
- **FR-09:** System SHALL extract all URLs from email body and analyze each independently
- **FR-10:** System SHALL detect AI-generated content in email body (GPTZero API + SVM fallback)
- **FR-11:** System SHALL label detected threat type: Credential Harvesting, BEC, Brand Impersonation, AI-Generated, Spear Phishing
- **FR-12:** Chrome extension SHALL extract email content from Gmail and Outlook Web DOM

#### Channel 3 — Deep Web Crawler Agent
- **FR-13:** System SHALL navigate to a target URL using a headless Playwright browser in a sandboxed Docker container
- **FR-14:** System SHALL intercept all network requests made by the page during execution
- **FR-15:** System SHALL extract and analyze all JavaScript files for: obfuscation, eval() abuse, crypto miners, keylogger patterns
- **FR-16:** System SHALL detect credential harvesting forms by comparing form action domain to page domain
- **FR-17:** System SHALL follow and log the full redirect chain
- **FR-18:** System SHALL take a screenshot and run visual similarity check against 15 brand reference pages
- **FR-19:** Crawler SHALL complete within 10 seconds maximum (timeout enforced)
- **FR-20:** Crawler SHALL run in isolated Docker container to prevent host system compromise

#### Channel 4 — Voice / Vishing Detection
- **FR-21:** System SHALL accept audio file upload (MP3, WAV, M4A, max 25MB)
- **FR-22:** System SHALL transcribe audio using OpenAI Whisper (local, no API cost)
- **FR-23:** System SHALL analyze transcript for 6 vishing tactic categories: False Urgency, False Authority, OTP Request, Fear Induction, Gift/Prize Scam, Secrecy Request
- **FR-24:** System SHALL identify the impersonated entity (bank name, government agency, tech company)
- **FR-25:** System SHALL return timestamped transcript with each vishing signal highlighted by position

#### Channel 5 — WhatsApp Scanner
- **FR-26:** System SHALL receive messages via WhatsApp Business API webhook (enterprise mode)
- **FR-27:** System SHALL respond to forwarded suspicious messages via WhatsApp bot within 10 seconds (forward-to-scan mode)
- **FR-28:** System SHALL accept pasted WhatsApp message text via web interface (universal mode)
- **FR-29:** System SHALL detect India-specific scam patterns: fake KYC, UPI fraud, fake government schemes, delivery scams

#### Channel 6 — QR Code Decoder
- **FR-30:** System SHALL decode QR code from uploaded image using pyzbar + OpenCV
- **FR-31:** System SHALL support right-click QR scanning from Chrome extension context menu
- **FR-32:** System SHALL run full URL analysis on decoded QR content
- **FR-33:** System SHALL trigger deep crawler if URL threat score > 50

### 2.2 Platform Requirements

#### Dashboard
- **FR-34:** Dashboard SHALL display real-time detection feed via WebSocket connection
- **FR-35:** Dashboard SHALL show threat breakdown by channel, type, and confidence level
- **FR-36:** Dashboard SHALL display geographic threat origin map
- **FR-37:** Dashboard SHALL include dedicated panels for: Deep Crawl reports, Voice analysis, WhatsApp scans, QR scans, AI-phishing detections, Alert management
- **FR-38:** Dashboard SHALL support alert resolution workflow (resolve, escalate, add notes)

#### Feedback & Retraining
- **FR-39:** System SHALL accept user feedback (correct/incorrect verdict) on any detection
- **FR-40:** System SHALL log all feedback to PostgreSQL with detection ID, user verdict, timestamp
- **FR-41:** System SHALL queue flagged detections for inclusion in next model retraining cycle

### 2.3 Non-Functional Requirements

| Requirement | Target |
|---|---|
| URL analysis latency | ≤ 300ms (cached) / ≤ 1s (cold) |
| Email analysis latency | ≤ 800ms |
| Deep crawler timeout | ≤ 10s hard limit |
| Voice transcription | ≤ 30s for 5-minute audio |
| API uptime during demo | 100% |
| Rate limiting | 10 req/min per IP (public endpoints) |
| Extension memory | ≤ 15MB |
| False positive rate | ≤ 3% on curated test set |

### 2.4 Out of Scope (Honest Boundaries)

- Real-time phone call interception (requires telecom infrastructure + legal framework)
- Personal WhatsApp message interception (E2E encryption, Meta policy)
- Automatic model retraining (scheduled, not real-time)
- SMS via carrier API (requires MDM/carrier partnership)
- iOS mobile app (Android-first in v2 roadmap)

---

## 3. User Stories

### Chrome Extension User
- As a user, I want the extension to automatically scan emails when I open them in Gmail, so I don't have to manually trigger scans
- As a user, I want to right-click any QR code image and scan it instantly
- As a user, I want to see a confidence percentage — not just red/green — so I can make informed decisions
- As a user, I want to mark a verdict as wrong so the system can learn from my feedback

### WhatsApp User
- As a user, I want to forward a suspicious WhatsApp message to a bot and get an instant threat verdict
- As a user, I want the bot reply to be in plain English with a clear recommendation, not technical jargon

### Security Analyst (Dashboard)
- As an analyst, I want to see all detections across all channels in one feed, so I can correlate attacks
- As an analyst, I want to trigger a deep crawl on any suspicious URL and see a full site threat report
- As an analyst, I want to upload a call recording and get a vishing analysis with timestamped signals

---

## 4. Constraints

- **Budget:** Zero. All tools, APIs, and infrastructure must have free tiers sufficient for demo
- **Time:** 7 days pre-hackathon build + 24 hours hackathon day
- **Team:** 6 members with mixed skillsets
- **Legal:** No breaking encryption, no carrier API access, no interception without user consent
- **Demo environment:** Laptop + mobile phone. No dedicated server during presentation (Railway free tier)
