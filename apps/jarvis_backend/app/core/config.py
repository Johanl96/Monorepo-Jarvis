"""
Core configuration — loaded from environment variables via .env file.
All sensitive values must be set in .env (never hardcoded).
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # --- Application ---
    APP_NAME: str = "Jarvis Backend"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"  # development | staging | production
    DEBUG: bool = True

    # --- API ---
    API_V1_PREFIX: str = "/api/v1"

    # --- CORS ---
    CORS_ORIGINS: List[str] = ["http://localhost", "http://localhost:8080"]

    # --- Security ---
    WEBHOOK_SECRET: str = "change_me_in_env"  # Shared secret for n8n webhook auth

    # --- Server ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # --- Database (future use) ---
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/jarvis"

    # --- Logging ---
    LOG_LEVEL: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance (singleton pattern)."""
    return Settings()


settings: Settings = get_settings()
