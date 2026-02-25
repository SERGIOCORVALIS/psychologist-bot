from __future__ import annotations

import json
from typing import AsyncIterator

from openai import AsyncOpenAI

from src.common.config import Settings
from src.llm_gateway.client import LLMClient, LLMRequest, LLMResponse


class OpenAILLMClient(LLMClient):
    def __init__(
        self,
        settings: Settings,
        model_name: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> None:
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key must be set for OpenAILLMClient")

        self._client = AsyncOpenAI(api_key=settings.openai_api_key.get_secret_value())
        self._model_name = model_name or settings.openai_model or "gpt-4.1-mini"
        self._temperature = temperature or settings.openai_temperature
        self._max_tokens = max_tokens or settings.openai_max_tokens

    async def complete(self, request: LLMRequest) -> LLMResponse:
        response = await self._client.responses.create(
            model=self._model_name,
            input=[
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_prompt},
            ],
            metadata=request.metadata,
            extra_headers={"Accept-Language": request.language},
            temperature=self._temperature,
            max_output_tokens=self._max_tokens,
        )

        content = response.output_text or ""
        usage_tokens = response.usage.total_tokens if response.usage else 0
        finish_reason = response.output[0].finish_reason if response.output else "unknown"

        return LLMResponse(
            content=content,
            usage_tokens=usage_tokens,
            provider="openai",
            finish_reason=finish_reason,
        )

    async def stream(self, request: LLMRequest) -> AsyncIterator[str]:
        stream = await self._client.responses.stream(
            model=self._model_name,
            input=[
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_prompt},
            ],
            metadata=request.metadata,
            extra_headers={"Accept-Language": request.language},
        )

        async for event in stream:
            if event.type == "response.output_text.delta":
                yield event.delta

        await stream.aclose()

