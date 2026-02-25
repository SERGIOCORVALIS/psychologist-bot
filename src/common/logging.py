from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


def configure_logging(level: str = "INFO") -> None:
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    timestamper = structlog.processors.TimeStamper(fmt="iso")

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            timestamper,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer()
            if numeric_level <= logging.DEBUG
            else structlog.processors.CallsiteParameterAdder(
                [structlog.processors.CallsiteParameter.PATHNAME]
            ),
            structlog.processors.EventRenamer("message"),
            structlog.dev.ConsoleRenderer()
            if numeric_level <= logging.DEBUG
            else structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(numeric_level),
        cache_logger_on_first_use=True,
    )

    logging.basicConfig(
        level=numeric_level,
        format="%(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def bind_request_context(request_id: str | None = None, **kwargs: Any) -> None:
    structlog.contextvars.clear_contextvars()
    if request_id:
        structlog.contextvars.bind_contextvars(request_id=request_id)
    if kwargs:
        structlog.contextvars.bind_contextvars(**kwargs)

