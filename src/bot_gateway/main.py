from __future__ import annotations

import asyncio
import logging
from typing import Any

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

from src.common.config import get_settings
from src.common.logging import configure_logging
from src.services import conversation_client


logger = logging.getLogger(__name__)


async def start_handler(message: Message) -> None:
    settings = get_settings()
    await conversation_client.send_event(
        user_id=message.from_user.id if message.from_user else 0,
        payload={
            "type": "start",
            "language": message.from_user.language_code if message.from_user else "en",
            "text": message.text or "",
        },
        settings=settings,
    )
    await message.answer("Welcome to Male Club. I'm setting things up for you.")


async def text_handler(message: Message) -> None:
    settings = get_settings()
    response = await conversation_client.send_event(
        user_id=message.from_user.id if message.from_user else 0,
        payload={
            "type": "message",
            "language": message.from_user.language_code if message.from_user else "en",
            "text": message.text or "",
        },
        settings=settings,
    )

    reply = response.get("reply", {})
    reply_type = reply.get("type")
    payload = reply.get("payload", {})

    if reply_type == "text" and payload.get("text"):
        await message.answer(payload["text"])

    actions = response.get("actions", [])
    if "offer_human_handoff" in actions:
        await message.answer(
            "If you would like to talk with a human specialist, tap /specialist and we will connect you.",
        )
    if "notify_crisis_team" in actions:
        await message.answer(
            "If you feel unsafe, contact your local emergency services or reach one of the hotlines we listed."
        )


async def main() -> None:
    settings = get_settings()
    configure_logging(level=settings.log_level)

    bot = Bot(settings.telegram_bot_token.get_secret_value())
    dp = Dispatcher()

    dp.message.register(start_handler, Command(commands=["start"]))
    dp.message.register(text_handler)

    logger.info("Starting bot gateway", extra={"environment": settings.environment})
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

