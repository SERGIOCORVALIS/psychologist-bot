from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator, Dict


@dataclass
class LLMRequest:
    system_prompt: str
    user_prompt: str
    language: str
    metadata: Dict[str, str]


@dataclass
class LLMResponse:
    content: str
    usage_tokens: int
    provider: str
    finish_reason: str


class LLMClient(ABC):
    @abstractmethod
    async def complete(self, request: LLMRequest) -> LLMResponse:
        """Execute a single completion request."""

    @abstractmethod
    async def stream(self, request: LLMRequest) -> AsyncIterator[str]:
        """Yield partial responses for streaming experiences."""


def select_client(settings) -> LLMClient:  # type: ignore[no-untyped-def]
    if settings.openai_api_key:
        from .providers import openai_client

        return openai_client.OpenAILLMClient(settings)

    raise RuntimeError("No LLM provider configured. Set OPENAI_API_KEY or another provider key.")

