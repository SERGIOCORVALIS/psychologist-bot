from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.conversation_service.services import orchestrator


router = APIRouter()
logger = logging.getLogger(__name__)


class MessagePayload(BaseModel):
    text: str | None = None
    language: str | None = Field(default=None, description="ISO 639-1 code")


class DialogueIngestRequest(BaseModel):
    telegram_user_id: int
    user_id: str | None = None
    message: MessagePayload
    metadata: dict[str, Any] | None = None


class DialogueIngestResponse(BaseModel):
    reply: dict[str, Any]
    state: dict[str, Any]
    actions: list[str]


@router.post("/ingest", response_model=DialogueIngestResponse)
async def ingest_dialogue(payload: DialogueIngestRequest) -> DialogueIngestResponse:
    try:
        result = await orchestrator.process_message(payload)
    except ValueError as exc:
        logger.warning("Invalid conversation payload", extra={"error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return DialogueIngestResponse(**result)

