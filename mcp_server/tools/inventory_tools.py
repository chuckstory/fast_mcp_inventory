"""Inventory management tools exposed through FastMCP."""

from __future__ import annotations

from typing import Any, Callable, Coroutine

from fastmcp import FastMCP

from mcp_server.db.connection import (
    execute_with_rowcount,
    fetch_all,
    fetch_one,
)
from mcp_server.models.inventory_model import (
    InventoryCreate,
    InventoryIdentifier,
    InventoryItem,
    InventoryUpdate,
)

ToolFn = Callable[..., Coroutine[Any, Any, Any]]


async def _get_item_or_raise(item_id: int) -> InventoryItem:
    record = await fetch_one("SELECT id, name, qty, price FROM inventory WHERE id = $1", item_id)
    if record is None:
        raise ValueError(f"Inventory item with id={item_id} not found")
    return InventoryItem.from_record(record)


def register_inventory_tools(app: FastMCP) -> None:
    """Attach all inventory-related tools to the provided FastMCP app."""

    @app.tool(description="List every item currently stored in inventory.")
    async def list_items() -> list[dict[str, Any]]:
        records = await fetch_all("SELECT id, name, qty, price FROM inventory ORDER BY id")
        return [InventoryItem.from_record(record).as_dict() for record in records]

    @app.tool(description="Fetch a single inventory item by its id.")
    async def get_item(id: int) -> dict[str, Any]:
        validated = InventoryIdentifier(id=id)
        item = await _get_item_or_raise(validated.id)
        return item.as_dict()

    @app.tool(description="Fetch a single inventory item by its name.")
    async def get_item_by_name(name: str) -> dict[str, Any]:
        record = await fetch_one(
            "SELECT id, name, qty, price FROM inventory WHERE LOWER(name) = LOWER($1)",
            name.strip()
        )
        if record is None:
            raise ValueError(f"Inventory item with name='{name}' not found")
        return InventoryItem.from_record(record).as_dict()

    @app.tool(description="Create a new inventory item and return it.")
    async def create_item(name: str, qty: int, price: float) -> dict[str, Any]:
        payload = InventoryCreate(name=name, qty=qty, price=price)
        record = await fetch_one(
            """
            INSERT INTO inventory (name, qty, price)
            VALUES ($1, $2, $3)
            RETURNING id, name, qty, price;
            """,
            payload.name,
            payload.qty,
            payload.price,
        )
        return InventoryItem.from_record(record).as_dict()  # type: ignore[arg-type]

    @app.tool(description="Update an existing inventory item by id and return the new values.")
    async def update_item(id: int, name: str, qty: int, price: float) -> dict[str, Any]:
        payload = InventoryUpdate(id=id, name=name, qty=qty, price=price)
        record = await fetch_one(
            """
            UPDATE inventory
            SET name = $2,
                qty = $3,
                price = $4
            WHERE id = $1
            RETURNING id, name, qty, price;
            """,
            payload.id,
            payload.name,
            payload.qty,
            payload.price,
        )
        if record is None:
            raise ValueError(f"Inventory item with id={payload.id} not found")
        return InventoryItem.from_record(record).as_dict()

    @app.tool(description="Delete an inventory item by id.")
    async def delete_item(id: int) -> dict[str, Any]:
        validated = InventoryIdentifier(id=id)
        rowcount = await execute_with_rowcount("DELETE FROM inventory WHERE id = $1", validated.id)
        if rowcount == 0:
            raise ValueError(f"Inventory item with id={validated.id} not found")
        return {"deleted": True, "id": validated.id}


__all__ = ["register_inventory_tools"]
