from __future__ import annotations

import json
from pathlib import Path

from fastapi.openapi.utils import get_openapi

from src.conversation_service.main import app as conversation_app


def export(app, path: Path) -> None:  # type: ignore[no-untyped-def]
    schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema, indent=2), encoding="utf-8")
    print(f"Exported OpenAPI schema to {path}")


def main() -> None:
    export(conversation_app, Path("docs/openapi/conversation_service.v1.json"))


if __name__ == "__main__":
    main()

