"""Pydantic models shared across inventory tools."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, field_validator


class InventoryBase(BaseModel):
    name: str = Field(..., min_length=1)
    qty: int = Field(..., ge=0)
    price: float = Field(..., ge=0)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must contain non-whitespace characters")
        return cleaned


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(InventoryBase):
    id: int = Field(..., ge=1)


class InventoryIdentifier(BaseModel):
    id: int = Field(..., ge=1)


class InventoryItem(InventoryBase):
    id: int

    @classmethod
    def from_record(cls, record: Any) -> "InventoryItem":
        price = record["price"]
        if isinstance(price, Decimal):
            price = float(price)
        return cls(id=record["id"], name=record["name"], qty=record["qty"], price=price)

    def as_dict(self) -> dict[str, Any]:
        return self.model_dump()
