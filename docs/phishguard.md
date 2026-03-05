PHISHGUARD AI

OMNIGUARD EDITION

Complete AI-Powered Cyber Threat Detection Platform

Smartathon 2025 \| Full Mega Project Document \| v2.0

1.  Executive Summary

PhishGuard AI OmniGuard Edition is a complete, multi-channel cyber
threat detection and prevention platform. It goes far beyond phishing
detection --- it is a unified security intelligence system that protects
users across every digital communication channel they use: email, web,
WhatsApp, voice calls, SMS, and QR codes.

The platform combines six specialized AI/ML modules into one coherent
system: a URL/domain classifier, a Deep Web Crawler Agent that actively
enters websites to detect malware and malicious code, a voice transcript
analyzer for vishing detection, a WhatsApp message scanner, a QR code
threat decoder, and a broad social engineering detector. All signals
feed into a unified React threat dashboard.

This is not just a phishing detector. It is a real-time cyber threat
intelligence platform --- the kind that enterprise SOC teams pay
hundreds of thousands of dollars for, rebuilt as an accessible,
AI-native system.

Coverage Matrix

2.  Problem Statement & Expanded Threat Landscape

2.1 Why This Problem Is Bigger Than Phishing

The original problem statement focused on phishing. The reality in 2025
is that phishing is just one attack vector in a much larger ecosystem of
social engineering and web-based threats. Attackers have diversified:

Voice calls (vishing) account for 26% of social engineering attacks ---
and success rates are higher than email because humans trust voice

WhatsApp scams increased 2,000% in India in 2023-2024 --- it is the
primary attack surface for the Indian population

QR code phishing (quishing) grew 587% in 2023 --- attackers use physical
QR codes in restaurants, parking meters, and offices

Drive-by malware on websites: 4.1 million websites infected with malware
at any given time

AI-generated attacks are now indistinguishable from human-written
content for most users and most tools

2.2 The Unified Threat Model

PhishGuard AI OmniGuard addresses all these vectors under one platform
because attackers use them in combination. A typical modern attack chain
looks like:

Attacker sends a WhatsApp message impersonating a bank

Message contains a QR code that links to a fake login page

The fake page downloads malware via a drive-by script

Victim gets a follow-up phone call from a 'bank representative' to
confirm the transaction

No single-channel tool catches this. PhishGuard OmniGuard does ---
because it monitors all four touchpoints.

2.3 What Existing Solutions Miss

3.  System Architecture --- OmniGuard Platform

3.1 Platform Overview

The OmniGuard platform is built as a hub-and-spoke architecture. Each
detection channel (email, web, voice, WhatsApp, QR, SMS) is a spoke that
sends data to a central Intelligence Hub (FastAPI backend). The hub runs
the appropriate ML module, logs results, and broadcasts to the React
dashboard via WebSocket.

3.2 Complete API Endpoint Reference

4.  ML Pipeline --- All 6 Detection Modules

4.1 URL & Domain Classifier (Module 1)

The primary and fastest signal. Operates on structural features only ---
no domain history required --- making it zero-day capable.

Features (38 total)

URL Structure: length, special char count, digit ratio, path depth,
query param count, @ symbol presence

Domain Analysis: subdomain count, TLD risk score, character entropy,
hyphen count, lookalike brand detection

Network Signals: domain age via WHOIS, IP-as-domain flag, redirect chain
length, HTTPS enforcement

Lexical Patterns: urgency keywords in URL (login, verify, secure,
update, account, suspended)

Reputation: VirusTotal community score, Google Safe Browsing flag,
AbuseIPDB score

Model: XGBoost --- Target: 97%+ accuracy, \<2% FPR, \<5ms inference

4.2 Deep Web Crawler Agent (Module 2 --- THE KEY DIFFERENTIATOR)

This is the most technically impressive module. It is an autonomous
agent that enters a website, executes JavaScript, follows redirects, and
analyzes everything it finds --- just like a user would. It detects
threats that a URL scan alone cannot find.

How the Crawler Agent Works

Receives a URL from /crawl-site endpoint

Launches a headless Playwright browser instance in a sandboxed Docker
container

Navigates to the URL, waits for full JS execution (captures dynamic
content)

Intercepts all network requests made by the page (XHR, fetch, WebSocket)

Extracts and analyzes all JavaScript --- looks for obfuscated code,
eval() abuse, crypto miners, keyloggers

Scans all iframes --- cross-origin iframes are a major malware delivery
vector

Analyzes all forms --- looks for password fields sending data to
third-party domains

Takes a screenshot --- runs visual similarity check against known brand
login pages

Checks all outbound links and resources against threat intelligence

Returns a full threat report with confidence scores per threat type

Threats the Crawler Detects

Critical Limitation --- Be Honest About This

The crawler runs in a sandboxed Docker container. Real malware may
detect sandbox environments and not execute.

Dynamic malware that only triggers after multiple visits or specific
user actions will be missed.

Crawling takes 3-8 seconds per site --- not suitable for real-time
scanning of every link. It is triggered on-demand or for high-suspicion
URLs (score \> 60).

Some sites block headless browsers via bot detection (Cloudflare, etc.)

4.3 Voice / Vishing Detection (Module 3)

Voice phishing (vishing) is one of the most dangerous attack vectors
because human trust in voice is hard-wired. Attackers impersonate banks,
government agencies, and tech support. This module analyzes transcripts
or recorded audio to detect vishing attempts.

Technical Pipeline

Audio Input: User uploads a recorded call (MP3/WAV) or pastes a
transcript via the mobile app or web interface

Speech-to-Text: OpenAI Whisper (open-source, runs locally) converts
audio to text transcript with speaker diarization

Transcript Analysis: Fine-tuned BERT classifier analyzes the transcript
for vishing signals

Output: Vishing score, impersonated entity, tactics detected,
recommendation

Vishing Signal Categories (What the Model Looks For)

Real-World Constraint --- Critical

REAL-TIME call interception: Not possible without a custom dialer app or
telecom-level integration. Both require legal frameworks and carrier
agreements.

What IS buildable: Post-call analysis via audio upload, or live
transcript via the user manually enabling call recording on their phone.

For the hackathon demo: Upload a pre-recorded fake vishing call and show
the transcript analysis in real time.

For v2 (mobile app): An Android app with call recording permission can
automatically send call audio to the backend after the call ends.

4.4 WhatsApp Message Scanner (Module 4)

WhatsApp is the dominant messaging platform in India with 500M+ users.
It is also the primary vector for scams targeting Indian users. This
module provides two integration modes depending on the deployment
context.

Mode 1: WhatsApp Business API (Enterprise)

Uses the official WhatsApp Business API (Meta Cloud API) --- fully legal
and supported

Businesses connect their WhatsApp Business number to the PhishGuard
webhook

Every incoming message is forwarded to /analyze-whatsapp before delivery

Flagged messages are held and the user is warned before viewing

Limitation: Only works for WhatsApp Business accounts, NOT personal
WhatsApp

Mode 2: Forward-to-Scan (Personal Users)

User forwards suspicious message to a dedicated PhishGuard WhatsApp
number

The PhishGuard bot (running on WhatsApp Business API) analyzes the
message and replies with a threat report within 5 seconds

This is fully buildable, legally compliant, and highly usable in a
hackathon demo

Similar to how ScamShield works in Singapore --- forward message, get
verdict

Mode 3: Manual Paste (Universal)

User pastes message text into the PhishGuard web extension or dashboard

Gets instant analysis --- works for any platform including Telegram,
Instagram DMs, etc.

WhatsApp-Specific Threat Patterns

Fake KYC update requests impersonating banks (most common in India)

Fake job offers with upfront fee requests

Investment scam messages with too-good returns ('Earn 10,000/day from
home')

Delivery package scam links (fake Amazon/Flipkart tracking pages)

Lottery/prize winner messages with data harvesting forms

Fake government scheme messages (PM Kisan, Aadhaar update)

4.5 QR Code Threat Decoder (Module 5)

QR phishing ('quishing') is a rapidly growing attack vector. Attackers
print malicious QR codes on physical media (fake parking tickets,
restaurant menus, email attachments) or embed them in documents.
Standard security tools never scan QR codes.

Technical Pipeline

User uploads a QR code image or scans via mobile camera in the
PhishGuard app

OpenCV + pyzbar decodes the QR code to extract the encoded URL or text

Decoded content is sent through the full URL classifier (Module 1)

If URL: sends to Deep Crawler Agent (Module 2) if score \> 50

If phone number: checks against known scam call databases

If text: sends through social engineering classifier (Module 6)

Output: threat verdict, decoded content, full analysis report

Why QR Is Uniquely Dangerous

Users cannot preview a QR code's destination before scanning --- unlike
URLs which are visible

Physical QR codes bypass all digital security tools entirely

Quishing attacks grew 587% in 2023 --- most organizations have zero
detection for them

This module makes PhishGuard the only student hackathon project to
address this vector

4.6 Social Engineering & Broad Attack Detector (Module 6)

Social engineering is the umbrella category that includes phishing,
vishing, smishing, pretexting, baiting, and scareware. This module
detects manipulation tactics in any text input regardless of channel.

The 7 Manipulation Tactic Categories Detected

AI-Generated Content Detection

All text inputs are additionally run through an AI authorship detector

GPTZero API (free tier): returns perplexity and burstiness scores

Low perplexity + low burstiness = high AI probability

Output: 'AI-Assisted Attack' label shown when AI probability \> 75%

This is the most forward-looking feature --- AI-generated attacks are
the fastest-growing threat category in 2025

5.  Chrome Extension --- Full Upgrade Specification

5.1 What Changes from the Prototype

5.2 Extension File Structure

manifest.json --- Manifest V3. Permissions: activeTab, storage,
contextMenus, scripting. Host permissions: FastAPI backend URL

background.js (Service Worker) --- Receives messages, calls appropriate
API endpoints, manages detection cache in chrome.storage

content.js --- Injected into all pages. Extracts email DOM
(Gmail/Outlook), scans all href links, intercepts form submissions

qr-scanner.js --- Context menu handler for right-click QR scanning.
Captures image element, sends to /decode-qr

overlay.js --- Renders colored risk badges on email view, highlights
links inline with risk color coding

popup.html + popup.js --- Shows current page risk score, scan history,
Deep Scan button, settings, dashboard link

6.  OmniGuard Threat Dashboard

6.1 All Dashboard Panels

7.  Pre-Hackathon Build Plan --- 7 Days

With the expanded scope, this is now a much larger project. Discipline
about what to build vs. what to simulate is critical.

BUILD vs SIMULATE Decision

7-Day Schedule

8.  Full Technology Stack

9.  Honest Limitations --- Full Platform

These are real. Know them cold. Judges respect honesty far more than
overclaiming.

10. Judge Q&A Preparation --- Expanded

11. 7-Minute Demo Script --- Full Platform

This is the exact demo flow for the hackathon. Practice it until every
transition is smooth. Each judge will have seen 20+ demos --- yours must
be the most memorable.

Opening (30 seconds)

'Today's cyberattacks don't come from one channel. They combine email,
WhatsApp, phone calls, and QR codes. PhishGuard OmniGuard is the only
platform that detects threats across all six channels in real time ---
and the only one that can enter a website and find what's hiding
inside.'

Scene 1: Email + AI-Phishing (90 seconds)

Open Gmail with pre-staged email from 'security@paypa1-verify.tk'

Extension scans --- shows '96% Phishing \| Brand Impersonation \|
AI-Generated: 89%'

Point to the AI-Generated label: 'This email has no typos, perfect
grammar. Traditional filters miss it. Our AI-authorship detector catches
it.'

Dashboard: card appears live in OmniGuard feed

Scene 2: Deep Web Crawler (90 seconds)

Take that same phishing URL. Click 'Deep Scan This Site' in extension
popup

Show the crawler working --- 'Entering site... Executing JavaScript...
Analyzing 4 suspicious scripts... Intercepting 2 form submissions...'

Show result: 'Credential Harvesting Form \| Data sent to 3rd party
domain \| 2 obfuscated JS scripts \| Fake SSL badge detected'

Say: 'VirusTotal checks the URL. We check what the site actually does
inside.'

Scene 3: QR Code Scan (45 seconds)

Show a printed QR code (pre-prepared). Right-click \> 'Scan with
PhishGuard'

Decode result: 'Decoded URL: http://amaz0n-delivery.xyz/track' → '94%
Phishing \| Credential Harvesting'

Say: 'This QR code was printed on a fake delivery notice. No other
security tool on your laptop would have caught this.'

Scene 4: WhatsApp Scanner (60 seconds)

Open WhatsApp on phone. Show a fake 'KYC Update' message from 'HDFC
Bank'

Forward it to the PhishGuard bot number

Within 5 seconds, bot replies: '⚠ THREAT DETECTED \| Social Engineering:
Authority Impersonation \| Credential Request Detected \| Confidence:
91% \| DO NOT share OTP'

Dashboard shows WhatsApp card in the live feed

Scene 5: Voice Vishing Analysis (60 seconds)

Play 10 seconds of a pre-recorded fake 'RBI CBI officer' vishing call

Upload the audio file to the Voice Analyzer panel

Show transcript appearing in real time. Highlighted in red: 'OTP request
detected', 'False authority: CBI officer', 'Fear induction: arrest
warrant', 'Secrecy request: do not tell family'

Vishing score: 97% \| Say: 'This is what 26% of cyberattacks sound like.
Now we can catch them.'

Scene 6: The Dashboard (45 seconds)

Full-screen the OmniGuard dashboard

Point to: 6 threats detected, 5 channels active, geographic map showing
attack origins

Say: 'This is what a SOC analyst sees. One platform. All 6 channels.
Real time.'

12. Team Roles --- Expanded

13. Product Roadmap --- Post Hackathon

14. Why PhishGuard OmniGuard Wins

The best demo is not the most impressive-sounding one.

It is the most honest, best-rehearsed, hardest-to-dismiss one.

Depth beats breadth. Working beats impressive. Honest beats hype.

PhishGuard AI OmniGuard Edition \| Smartathon 2025 \| Confidential

Document Version 2.0 \| 6-Module Platform \| Team of 6
