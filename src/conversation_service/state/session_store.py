from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict

import orjson

from src.common.redis import get_redis


SESSION_TTL_SECONDS = 60 * 60 * 24  # 24 hours


@dataclass
class Session:
    telegram_user_id: int
    language: str = "en"
    context: Dict[str, Any] = field(default_factory=dict)


class RedisSessionStore:
    def __init__(self) -> None:
        self._redis = get_redis()

    async def get_session(self, telegram_user_id: int) -> Session:
        key = self._key(telegram_user_id)
        raw = await self._redis.get(key)
        if not raw:
            return Session(telegram_user_id=telegram_user_id)

        data = orjson.loads(raw)
        return Session(
            telegram_user_id=data["telegram_user_id"],
            language=data.get("language", "en"),
            context=data.get("context", {}),
        )

    async def update_session(
        self,
        telegram_user_id: int,
        language: str,
        context: Dict[str, Any],
    ) -> None:
        key = self._key(telegram_user_id)
        session = Session(telegram_user_id=telegram_user_id, language=language, context=context)
        await self._redis.setex(key, SESSION_TTL_SECONDS, orjson.dumps(asdict(session)))

    @staticmethod
    def _key(telegram_user_id: int) -> str:
        return f"session:{telegram_user_id}"


session_store = RedisSessionStore()

