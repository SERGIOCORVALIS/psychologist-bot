from __future__ import annotations

import asyncio
from pathlib import Path

import asyncpg
import pandas as pd

from src.common.config import get_settings


SAFETY_QUERY = """
SELECT created_at::date AS day, COUNT(*) AS safety_events
FROM safety_events
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY day
ORDER BY day;
"""

ENGAGEMENT_QUERY = """
SELECT started_at::date AS day, COUNT(*) AS sessions
FROM conversation_sessions
WHERE started_at >= NOW() - INTERVAL '30 days'
GROUP BY day
ORDER BY day;
"""


async def fetch_dataframe(query: str) -> pd.DataFrame:
    settings = get_settings()
    conn = await asyncpg.connect(settings.postgres_dsn)
    try:
        records = await conn.fetch(query)
        return pd.DataFrame(records, columns=[key for key in records[0].keys()]) if records else pd.DataFrame()
    finally:
        await conn.close()


async def main() -> None:
    safety_df, engagement_df = await asyncio.gather(
        fetch_dataframe(SAFETY_QUERY),
        fetch_dataframe(ENGAGEMENT_QUERY),
    )

    merged = pd.merge(engagement_df, safety_df, on="day", how="outer").fillna(0)
    merged["safety_rate_per_100_sessions"] = merged.apply(
        lambda row: (row["safety_events"] / row["sessions"] * 100) if row["sessions"] else 0,
        axis=1,
    )

    output = Path("reports/safety_engagement_correlation.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output, index=False)
    print(f"Correlation report saved to {output}")


if __name__ == "__main__":
    asyncio.run(main())

