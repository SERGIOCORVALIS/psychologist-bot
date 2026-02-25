from __future__ import annotations

import logging
from typing import Any, Dict

import httpx

from src.common.config import Settings


logger = logging.getLogger(__name__)


async def send_event(user_id: int, payload: Dict[str, Any], settings: Settings) -> Dict[str, Any]:
    url = f"{settings.conversation_service_url.rstrip('/')}/v1/dialogues/ingest"
    body = {
        "telegram_user_id": user_id,
        "user_id": None,
        "message": {"text": payload.get("text"), "language": payload.get("language")},
        "metadata": payload,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, json=body)
        response.raise_for_status()
        data = response.json()

    logger.debug("Conversation service response", extra={"response": data})
    return data

