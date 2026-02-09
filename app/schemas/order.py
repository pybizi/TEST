"""Order schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.order import OrderStatus


class OrderCreate(BaseModel):
    """Order creation payload."""

    items: list[dict[str, Any]]
    total_price: float = Field(gt=0)


class OrderRead(BaseModel):
    """Order response model."""

    id: UUID
    user_id: int
    items: list[dict[str, Any]]
    total_price: float
    status: OrderStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    """Order status update payload."""

    status: OrderStatus
