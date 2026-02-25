from __future__ import annotations

import asyncio
import random
import string
from typing import Any

import httpx


MESSAGES = [
    "I'm feeling stressed about work deadlines.",
    "Мне тяжело справляться с тревогой перед сном.",
    "How can I improve communication with my partner?",
    "Чувствую себя выгоревшим и не знаю, что делать.",
]


async def send_message(client: httpx.AsyncClient, text: str) -> dict[str, Any]:
    payload = {
        "telegram_user_id": random.randint(10_000, 99_999),
        "message": {"text": text, "language": "auto"},
        "metadata": {"type": "smoke"},
    }
    response = await client.post("http://localhost:8000/v1/dialogues/ingest", json=payload)
    response.raise_for_status()
    return response.json()


async def main() -> None:
    async with httpx.AsyncClient(timeout=5.0) as client:
        tasks = [send_message(client, random.choice(MESSAGES)) for _ in range(20)]
        results = await asyncio.gather(*tasks)

    success = sum(1 for result in results if result.get("reply"))
    print(f"Smoke test complete. Successful replies: {success}/{len(results)}")


if __name__ == "__main__":
    asyncio.run(main())

