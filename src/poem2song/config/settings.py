"""Typed application settings."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    log_level: str = "INFO"

    confessor_model: str = "MiniMax-M2.7"
    music_director_model: str = "MiniMax-M2.7"
    arranger_model: str = "MiniMax-M2.7"
    minimax_music_model: str = "music-2.6"

    minimax_api_key: SecretStr | None = None
    minimax_group_id: str | None = None
    minimax_base_url: str = "https://api.minimax.io"

    minimax_text_timeout_seconds: float = 30.0
    minimax_music_timeout_seconds: float = 60.0
    provider_max_retries: int = 2
    provider_retry_backoff_seconds: float = 0.5


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings instance."""

    return Settings()
