"""WebSocket routes for live AI tutoring."""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services import tutor_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/tutor/{conversation_id}")
async def tutor_websocket(websocket: WebSocket, conversation_id: str):
    """Live AI tutor chat via WebSocket. Streams responses token by token."""
    await websocket.accept()

    # Extract auth from query params (WebSocket can't use Authorization header easily)
    token = websocket.query_params.get("token", "")
    org_id = websocket.query_params.get("org_id", "")
    user_id = websocket.query_params.get("user_id", "")

    if not user_id or not org_id:
        await websocket.send_json({"type": "error", "content": "Missing authentication"})
        await websocket.close()
        return

    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "content": "Invalid JSON"})
                continue

            msg_type = message.get("type", "")
            content = message.get("content", "")
            lesson_id = message.get("lesson_id")

            if msg_type != "message" or not content:
                await websocket.send_json({"type": "error", "content": "Invalid message format"})
                continue

            # Stream the response
            async for chunk in tutor_service.stream_response(
                conversation_id=conversation_id,
                content=content,
                user_id=user_id,
                org_id=org_id,
                lesson_id=lesson_id,
            ):
                await websocket.send_text(chunk)

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected: conversation=%s user=%s", conversation_id, user_id)
    except Exception as exc:
        logger.error("WebSocket error: %s", exc)
        try:
            await websocket.send_json({"type": "error", "content": "Internal error"})
            await websocket.close()
        except Exception:
            pass
