"""Async SQLAlchemy 2.0 database engine wrapper (NullPool on AWS Lambda)."""

from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from core.domain import to_async_url


class Base(DeclarativeBase):
    """Declarative base for service SQLAlchemy models."""


class Database:
    """Thin async engine lifecycle wrapper for readiness checks and sessions."""

    def __init__(self, url: str) -> None:
        normalized = to_async_url(url)
        if normalized.startswith("sqlite") and ":memory:" not in normalized:
            db_file = normalized.split("///", 1)[-1]
            if db_file:
                Path(db_file).parent.mkdir(parents=True, exist_ok=True)
        kwargs: dict[str, object] = {"pool_pre_ping": True}
        if os.environ.get("AWS_LAMBDA_FUNCTION_NAME") or not normalized.startswith("sqlite"):
            kwargs["poolclass"] = NullPool
        self.engine: AsyncEngine = create_async_engine(normalized, **kwargs)

    async def ping(self) -> bool:
        """Return True when ``SELECT 1`` succeeds against the configured database."""
        try:
            async with self.engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    async def dispose(self) -> None:
        """Close any pooled connections on shutdown."""
        await self.engine.dispose()
