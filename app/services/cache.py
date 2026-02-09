"""Cache helpers for orders."""

import json
from typing import Any, Optional

from redis.asyncio import Redis

from app.core.config import get_settings

settings = get_settings()


def _order_cache_key(order_id: str) -> str:
    return f"order:{order_id}"


async def get_cached_order(redis: Redis, order_id: str) -> Optional[dict[str, Any]]:
    """Get cached order by ID."""
    payload = await redis.get(_order_cache_key(order_id))
    if payload is None:
        return None
    return json.loads(payload)


async def set_cached_order(redis: Redis, order_id: str, data: dict[str, Any]) -> None:
    """Cache order payload with TTL."""
    await redis.set(_order_cache_key(order_id), json.dumps(data), ex=settings.cache_ttl_seconds)


async def invalidate_order(redis: Redis, order_id: str) -> None:
    """Invalidate cached order."""
    await redis.delete(_order_cache_key(order_id))
