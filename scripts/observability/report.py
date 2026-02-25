from __future__ import annotations

import datetime as dt
import os
from typing import Any

import httpx


GRAFANA_API_URL = os.environ.get("GRAFANA_API_URL")
GRAFANA_API_TOKEN = os.environ.get("GRAFANA_API_TOKEN")
DASHBOARD_UID = os.environ.get("GRAFANA_DASHBOARD_UID", "male-club-ops")


def fetch_panel_data(client: httpx.Client, panel_id: int, from_minutes: int = 60) -> dict[str, Any]:
    now = dt.datetime.utcnow()
    params = {
        "from": int((now - dt.timedelta(minutes=from_minutes)).timestamp() * 1000),
        "to": int(now.timestamp() * 1000),
    }
    response = client.get(
        f"/api/dashboards/uid/{DASHBOARD_UID}/panels/{panel_id}/query",
        params=params,
    )
    response.raise_for_status()
    return response.json()


def summarize_metric(series: list[dict[str, Any]]) -> str:
    if not series:
        return "no data"
    points = [point[1] for s in series for point in s.get("datapoints", []) if point[1] is not None]
    if not points:
        return "no datapoints"
    return f"avg={sum(points)/len(points):.2f}, max={max(points):.2f}"


def main() -> None:
    if not GRAFANA_API_URL or not GRAFANA_API_TOKEN:
        raise SystemExit("Set GRAFANA_API_URL and GRAFANA_API_TOKEN env vars")

    headers = {"Authorization": f"Bearer {GRAFANA_API_TOKEN}"}
    with httpx.Client(base_url=GRAFANA_API_URL, headers=headers, timeout=10.0) as client:
        latency = fetch_panel_data(client, panel_id=2)
        token_usage = fetch_panel_data(client, panel_id=4)
        safety_events = fetch_panel_data(client, panel_id=6)

    print("Observability Snapshot (last 60 min):")
    print(f"- Conversation latency: {summarize_metric(latency.get('series', []))}")
    print(f"- LLM token usage: {summarize_metric(token_usage.get('series', []))}")
    print(f"- Safety escalations: {summarize_metric(safety_events.get('series', []))}")


if __name__ == "__main__":
    main()

