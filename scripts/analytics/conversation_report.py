from __future__ import annotations

import asyncio
import csv
from pathlib import Path

import asyncpg

from src.common.config import get_settings


QUERY_PATH = Path("analytics/sql/conversation_dropoffs.sql")


async def run_query() -> list[asyncpg.Record]:
    settings = get_settings()
    conn = await asyncpg.connect(settings.postgres_dsn)
    try:
        query = QUERY_PATH.read_text(encoding="utf-8")
        return await conn.fetch(query)
    finally:
        await conn.close()


async def main() -> None:
    rows = await run_query()
    output = Path("reports/conversation_dropoffs.csv")
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["flow_node", "sessions_reached", "reach_percent"])
        for row in rows:
            writer.writerow([row["flow_node"], row["sessions_reached"], row["reach_percent"]])

    print(f"Conversation drop-off report saved to {output}")


if __name__ == "__main__":
    asyncio.run(main())

