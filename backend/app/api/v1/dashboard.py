"""
PhishGuard AI OmniGuard — Dashboard API & WebSocket
GET /dashboard/stats, WebSocket /ws/feed
"""

import asyncio
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import get_logger
from app.db.crud import get_dashboard_stats, get_recent_detections
from app.dependencies import get_db

logger = get_logger("api.dashboard")
router = APIRouter()

# WebSocket connection manager
_active_connections: set[WebSocket] = set()


async def broadcast_detection(detection_data: dict[str, Any]) -> None:
    """Broadcast a detection event to all connected WebSocket clients."""
    if not _active_connections:
        return

    message = json.dumps({
        "type": "detection",
        "data": detection_data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }, default=str)

    dead_connections = set()
    for ws in _active_connections.copy():
        try:
            await ws.send_text(message)
        except Exception:
            dead_connections.add(ws)

    # Remove dead connections
    _active_connections.difference_update(dead_connections)


@router.websocket("/ws/feed")
async def websocket_feed(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time threat feed.
    Clients connect here to receive live detection events.
    """
    await websocket.accept()
    _active_connections.add(websocket)
    logger.info(
        "WebSocket client connected",
        extra={"extra_data": {"active_clients": len(_active_connections)}},
    )

    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to PhishGuard OmniGuard threat feed",
            "active_clients": len(_active_connections),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        # Keep alive ping loop
        while True:
            try:
                # Wait for messages from client (or timeout for ping)
                data = await asyncio.wait_for(
                    websocket.receive_text(), timeout=30.0
                )
                # Handle client messages if needed
                if data == "ping":
                    await websocket.send_json({"type": "pong"})
            except asyncio.TimeoutError:
                # Send keepalive ping
                try:
                    await websocket.send_json({
                        "type": "ping",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    })
                except Exception:
                    break

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.warning(
            "WebSocket error",
            extra={"extra_data": {"error": str(e)}},
        )
    finally:
        _active_connections.discard(websocket)
        logger.info(
            "WebSocket client disconnected",
            extra={"extra_data": {"active_clients": len(_active_connections)}},
        )


@router.get("/dashboard/stats")
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get dashboard statistics for the last 24 hours.
    Returns total detections, grouped by channel and verdict.
    """
    stats = await get_dashboard_stats(db)
    stats["active_connections"] = len(_active_connections)
    return stats


@router.get("/dashboard/detections")
async def dashboard_detections(
    limit: int = 50,
    channel: str = None,
    verdict: str = None,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Get recent detections with optional filters."""
    detections = await get_recent_detections(db, limit=limit, channel=channel, verdict=verdict)
    return {
        "detections": [
            {
                "id": str(d.id),
                "channel": d.channel,
                "threat_type": d.threat_type,
                "confidence": d.confidence,
                "verdict": d.verdict,
                "input_hash": d.input_hash,
                "metadata": d.metadata_,
                "is_resolved": d.is_resolved,
                "created_at": d.created_at.isoformat() if d.created_at else None,
            }
            for d in detections
        ],
        "total": len(detections),
    }
