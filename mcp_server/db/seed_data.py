"""Seed data helpers for populating the inventory table."""

from __future__ import annotations

from typing import Iterable

import asyncpg

SAMPLE_ITEMS: tuple[tuple[str, int, float], ...] = (
    ("Laptop", 10, 35000.0),
    ("Keyboard", 50, 700.0),
    ("Mouse", 40, 500.0),
    ("Monitor", 20, 4500.0),
)


async def seed_inventory(pool: asyncpg.Pool, items: Iterable[tuple[str, int, float]] | None = None) -> None:
    """Insert or update default inventory rows in an idempotent manner."""
    payload = list(items) if items is not None else list(SAMPLE_ITEMS)
    if not payload:
        return

    async with pool.acquire() as conn:
        async with conn.transaction():
            for name, qty, price in payload:
                await conn.execute(
                    """
                    INSERT INTO inventory (name, qty, price)
                    VALUES ($1, $2, $3)
                    ON CONFLICT (name)
                    DO UPDATE SET qty = EXCLUDED.qty, price = EXCLUDED.price;
                    """,
                    name,
                    qty,
                    price,
                )
