from __future__ import annotations

import logging

from fastapi import FastAPI

from src.common.config import get_settings
from src.common.logging import configure_logging
from src.conversation_service.routes import dialogues


logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(level=settings.log_level)

    app = FastAPI(title="Male Club Conversation Service", version="0.1.0")
    app.include_router(dialogues.router, prefix="/v1/dialogues", tags=["dialogues"])

    @app.get("/healthz")
    async def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    logger.info("Conversation service initialized", extra={"environment": settings.environment})
    return app


app = create_app()

