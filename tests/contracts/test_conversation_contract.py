from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

import pytest
from fastapi.testclient import TestClient

from src.conversation_service.main import app
from src.conversation_service.services import orchestrator


@dataclass
class StubSession:
    language: str = "en"
    context: dict[str, Any] = None

    def __post_init__(self) -> None:
        if self.context is None:
            self.context = {}


class StubSessionStore:
    async def get_session(self, telegram_user_id: int) -> StubSession:
        return StubSession()

    async def update_session(self, *args, **kwargs) -> None:  # noqa: D401
        return None


class StubLLM:
    async def complete(self, request):  # type: ignore[no-untyped-def]
        from src.llm_gateway.client import LLMResponse

        return LLMResponse(
            content="Thank you for sharing. Try a slow breathing exercise and consider talking to someone you trust.",
            usage_tokens=42,
            provider="stub",
            finish_reason="stop",
        )


@pytest.fixture(autouse=True)
def patch_orchestrator(monkeypatch):
    monkeypatch.setattr(orchestrator, "session_store", StubSessionStore())
    monkeypatch.setattr(orchestrator.llm_client, "select_client", lambda settings: StubLLM())


def test_ingest_contract() -> None:
    client = TestClient(app)

    payload = {
        "telegram_user_id": 12345,
        "message": {"text": "Feeling stressed lately", "language": "en"},
        "metadata": {"flow_node": "onboarding.intro"},
    }

    response = client.post("/v1/dialogues/ingest", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["reply"]["payload"]["text"].startswith("Thank you for sharing")
    assert body["state"]["language"] == "en"
    assert body["actions"] == []

