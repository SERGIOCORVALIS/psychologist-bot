from __future__ import annotations

import asyncio
import csv
import hashlib
from pathlib import Path

import asyncpg

from src.common.config import get_settings


QUERY = """
SELECT c.id, c.user_id, c.started_at, c.ended_at, c.risk_level
FROM conversation_sessions c
WHERE c.started_at >= NOW() - INTERVAL '90 days'
"""


def anonymize_user(user_id: str | None) -> str:
    if not user_id:
        return "anon"
    return hashlib.sha256(user_id.encode("utf-8")).hexdigest()[:12]


async def fetch_rows() -> list[asyncpg.Record]:
    settings = get_settings()
    conn = await asyncpg.connect(settings.postgres_dsn)
    try:
        return await conn.fetch(QUERY)
    finally:
        await conn.close()


async def main() -> None:
    rows = await fetch_rows()
    output = Path("data/anonymized/conversation_sessions.csv")
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["session_id", "user_hash", "started_at", "ended_at", "risk_level"])
        for row in rows:
            writer.writerow(
                [
                    str(row["id"]),
                    anonymize_user(row["user_id"]),
                    row["started_at"],
                    row["ended_at"],
                    row["risk_level"],
                ]
            )

    print(f"Anonymized sessions exported to {output}")


if __name__ == "__main__":
    asyncio.run(main())

