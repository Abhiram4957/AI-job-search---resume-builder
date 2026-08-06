"""SQLAlchemy engine and session management."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import PROJECT_ROOT, get_settings
from app.db.base import Base
import app.models  # noqa: F401 - registers models with Base.metadata.


def _database_connect_args(database_url: str) -> dict[str, Any]:
    if database_url.startswith("sqlite"):
        return {"check_same_thread": False, "timeout": 30.0}
    return {}


def _prepare_sqlite_directory(database_url: str) -> None:
    if database_url.startswith("sqlite:///./"):
        relative_path = database_url.removeprefix("sqlite:///./")
        (PROJECT_ROOT / relative_path).parent.mkdir(parents=True, exist_ok=True)


def create_database_engine() -> Engine:
    """Create an engine for SQLite development or PostgreSQL deployment."""
    database_url = get_settings().database_url
    _prepare_sqlite_directory(database_url)
    return create_engine(
        database_url,
        connect_args=_database_connect_args(database_url),
        pool_pre_ping=True,
    )


engine = create_database_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and close it after the request completes."""
    database_session = SessionLocal()
    try:
        yield database_session
    finally:
        database_session.close()


def initialize_database() -> None:
    """Create initial tables for a new local database instance."""
    Base.metadata.create_all(bind=engine)
