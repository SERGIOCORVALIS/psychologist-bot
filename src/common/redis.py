from __future__ import annotations

from typing import Any

from redis import asyncio as redis_asyncio

from src.common.config import get_settings


_redis: redis_asyncio.Redis[Any] | None = None


def get_redis() -> redis_asyncio.Redis[Any]:
    global _redis
    if _redis is None:
        settings = get_settings()
        _redis = redis_asyncio.from_url(settings.redis_url, encoding="utf-8", decode_responses=True)
    return _redis

