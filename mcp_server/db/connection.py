"""Database connection management for the FastMCP inventory server."""

from __future__ import annotations

import os
import asyncio
from typing import Any

import asyncpg

_POOL: asyncpg.Pool | None = None


class DatabaseConfigError(RuntimeError):
    """Raised when the database configuration is invalid."""


def _get_database_settings() -> dict[str, Any]:
    """Pull a fully-populated asyncpg configuration dictionary from env vars."""
    host = os.getenv("DATABASE_HOST", "localhost")
    port_raw = os.getenv("DATABASE_PORT", "5432")
    try:
        port = int(port_raw)
    except ValueError as exc:  # pragma: no cover - defensive guard
        raise DatabaseConfigError("DATABASE_PORT must be an integer") from exc

    return {
        "host": host,
        "port": port,
        "user": os.getenv("DATABASE_USER", "admin"),
        "password": os.getenv("DATABASE_PASSWORD", "admin123"),
        "database": os.getenv("DATABASE_NAME", "inventorydb"),
        "command_timeout": 60,
        "statement_cache_size": 0,  # avoid subtle cache issues with migrations
    }


async def get_pool() -> asyncpg.Pool:
    """Return a singleton asyncpg pool with simple startup retry logic."""
    global _POOL
    if _POOL is None:
        settings = _get_database_settings()
        delay = 0.5
        last_error: Exception | None = None
        for _ in range(6):
            try:
                _POOL = await asyncpg.create_pool(**settings, min_size=1, max_size=5)
                break
            except OSError as exc:
                last_error = exc
                await asyncio.sleep(delay)
                delay = min(delay * 2, 5)
        if _POOL is None:
            raise RuntimeError("Could not connect to PostgreSQL") from last_error
    return _POOL


async def close_pool() -> None:
    """Close the global pool if it has been initialized."""
    global _POOL
    if _POOL is not None:
        await _POOL.close()
        _POOL = None


async def init_db() -> None:
    """Ensure the database schema exists and seed it with demo data."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                qty INTEGER NOT NULL CHECK (qty >= 0),
                price NUMERIC(12, 2) NOT NULL CHECK (price >= 0)
            );
            """
        )

    from .seed_data import seed_inventory

    await seed_inventory(pool)


async def fetch_all(query: str, *params: Any) -> list[asyncpg.Record]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.fetch(query, *params)


async def fetch_one(query: str, *params: Any) -> asyncpg.Record | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow(query, *params)


async def execute(query: str, *params: Any) -> str:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.execute(query, *params)


async def execute_with_rowcount(query: str, *params: Any) -> int:
    """Execute a statement and return the affected row count."""
    command_tag = await execute(query, *params)
    try:
        _, rows = command_tag.split()
        return int(rows)
    except ValueError:
        return 0
