from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseSettings, Field, HttpUrl, SecretStr


class Settings(BaseSettings):
    environment: Literal["local", "staging", "production"] = Field(default="local")
    log_level: str = Field(default="INFO")

    telegram_bot_token: SecretStr
    openai_api_key: SecretStr | None = None
    openai_model: str | None = None
    openai_temperature: float = Field(default=0.6)
    openai_max_tokens: int = Field(default=512)
    anthropic_api_key: SecretStr | None = None
    azure_openai_endpoint: HttpUrl | None = None
    azure_openai_api_key: SecretStr | None = None

    redis_url: str = Field(default="redis://localhost:6379/0")
    postgres_dsn: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/male_club"
    )
    conversation_service_url: str = Field(default="http://conversation-service:8000")
    safety_service_url: str = Field(default="http://safety-service:8001")
    qdrant_url: str = Field(default="http://localhost:6333")
    qdrant_api_key: SecretStr | None = None

    otlp_endpoint: str = Field(default="http://localhost:4317")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]

