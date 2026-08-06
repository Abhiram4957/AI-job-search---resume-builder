"""Centralized environment configuration for the AgentHire backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_URL = "sqlite:///./data/agenthire.db"
DEFAULT_CORS_ORIGINS = ("http://localhost", "http://localhost:80", "http://localhost:3000", "http://localhost:5173", "http://127.0.0.1")


def _parse_origins(value: str | None) -> tuple[str, ...]:
    if not value or not value.strip():
        return DEFAULT_CORS_ORIGINS
    origins = tuple(origin.strip().rstrip("/") for origin in value.split(",") if origin.strip())
    if not origins:
        return DEFAULT_CORS_ORIGINS
    return origins


@dataclass(frozen=True)
class Settings:
    """Validated backend settings loaded from environment variables."""

    app_name: str
    app_version: str
    database_url: str
    cors_origins: tuple[str, ...]
    groq_api_key: str | None
    groq_model: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load environment configuration once for the current process."""
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    database_url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL).strip()
    if not database_url:
        raise ValueError("DATABASE_URL must not be empty.")
    return Settings(
        app_name="AgentHire API",
        app_version="0.1.0",
        database_url=database_url,
        cors_origins=_parse_origins(os.getenv("CORS_ORIGINS")),
        groq_api_key=os.getenv("GROQ_API_KEY") or None,
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip(),
    )
