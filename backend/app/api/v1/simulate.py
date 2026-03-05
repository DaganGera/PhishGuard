"""
PhishGuard AI OmniGuard — SMS Simulator WebSocket Endpoint
Streams pre-scripted SMS messages through the ML pipeline for demo purposes.
"""

import asyncio
import json
import os
import random
from datetime import datetime, timezone
from typing import List, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.logger import get_logger

logger = get_logger("sms_simulator")
router = APIRouter()

# Active SMS simulator connections
sms_connections: Set[WebSocket] = set()


def load_sms_scripts() -> List[dict]:
    """Load the SMS demo script JSON."""
    script_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "data", "sms_demo_script.json"
    )
    try:
        with open(script_path, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load SMS scripts: {e}")
        return []


def analyze_sms_text(text: str) -> dict:
    """
    Quick heuristic SMS analysis (used when ML models not loaded).
    In production, this calls the full /analyze/text pipeline.
    """
    text_lower = text.lower()

    # Phishing indicators
    phishing_signals = []
    score = 0

    urgency_words = ["urgent", "immediately", "now", "today", "blocked", "suspended",
                     "expires", "action required", "within 24", "within 7 days"]
    for word in urgency_words:
        if word in text_lower:
            phishing_signals.append(f"Urgency: '{word}'")
            score += 12

    # Suspicious URLs
    risky_tlds = [".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".buzz", ".top",
                  ".click", ".link"]
    for tld in risky_tlds:
        if tld in text_lower:
            phishing_signals.append(f"Risky TLD: {tld}")
            score += 20

    # URL shorteners
    shorteners = ["bit.ly", "tinyurl", "goo.gl", "t.co", "is.gd", "wa.me"]
    for s in shorteners:
        if s in text_lower:
            phishing_signals.append(f"URL shortener: {s}")
            score += 10

    # Money/prize lures
    money_words = ["won", "prize", "gift", "free", "cashback", "refund",
                   "reward", "₹", "lottery", "claim"]
    for word in money_words:
        if word in text_lower:
            phishing_signals.append(f"Money lure: '{word}'")
            score += 10

    # Fear tactics
    fear_words = ["blocked", "frozen", "suspended", "legal action", "arrest",
                  "investigation", "misused", "cut", "overdue"]
    for word in fear_words:
        if word in text_lower:
            phishing_signals.append(f"Fear tactic: '{word}'")
            score += 12

    # Brand impersonation
    brands = ["sbi", "hdfc", "icici", "paypal", "amazon", "netflix", "apple",
              "google", "whatsapp", "rbi", "police", "govt"]
    for brand in brands:
        if brand in text_lower and any(tld in text_lower for tld in risky_tlds):
            phishing_signals.append(f"Brand impersonation: {brand}")
            score += 15

    score = min(score, 100)

    if score >= 70:
        verdict = "PHISHING"
    elif score >= 40:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    return {
        "score": score,
        "verdict": verdict,
        "threat_type": "sms_scam" if verdict == "PHISHING" else "none",
        "confidence": min(score + 10, 100) / 100,
        "signals": phishing_signals[:5],
        "channel": "sms",
        "simulated": True,
    }


async def broadcast_sms_event(event: dict):
    """Send an event to all connected SMS simulator clients."""
    dead = set()
    for ws in sms_connections:
        try:
            await ws.send_json(event)
        except Exception:
            dead.add(ws)
    sms_connections.difference_update(dead)


@router.websocket("/ws/sms-simulator")
async def sms_simulator_websocket(websocket: WebSocket):
    """
    WebSocket endpoint that streams SMS analysis events.
    Picks messages from the demo script every 8-15 seconds,
    runs them through analysis, and broadcasts results.
    """
    await websocket.accept()
    sms_connections.add(websocket)
    logger.info("SMS simulator client connected")

    scripts = load_sms_scripts()
    if not scripts:
        await websocket.send_json({"error": "No SMS scripts loaded"})
        await websocket.close()
        return

    try:
        idx = 0
        while True:
            # Pick next message (loop after completing all)
            sms = scripts[idx % len(scripts)]
            idx += 1

            # Analyze the message
            analysis = analyze_sms_text(sms["text"])

            # Build event payload
            event = {
                "type": "sms_detection",
                "id": sms["id"],
                "sender": sms["sender"],
                "text": sms["text"],
                "analysis": analysis,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "simulated": True,
            }

            # Broadcast to all connected clients
            await broadcast_sms_event(event)

            # Also send directly to this client
            try:
                await websocket.send_json(event)
            except Exception:
                break

            # Random delay 8-15 seconds
            delay = random.uniform(8, 15)
            await asyncio.sleep(delay)

    except WebSocketDisconnect:
        logger.info("SMS simulator client disconnected")
    except Exception as e:
        logger.error(f"SMS simulator error: {e}")
    finally:
        sms_connections.discard(websocket)
