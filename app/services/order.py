"""Order business logic."""

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.crud.order import order_crud
from app.integrations.rabbitmq import publish_new_order
from app.integrations.redis_client import get_redis
from app.models.order import Order, OrderStatus
from app.schemas.order import OrderCreate, OrderRead
from app.services.cache import get_cached_order, invalidate_order, set_cached_order

settings = get_settings()


class OrderService:
    """Order workflow service."""

    async def create_order(
        self,
        session: AsyncSession,
        user_id: int,
        data: OrderCreate,
    ) -> Order:
        """Create order, cache it, and publish event."""
        order = await order_crud.create(
            session=session,
            user_id=user_id,
            items=data.items,
            total_price=data.total_price,
        )
        await publish_new_order(order_id=str(order.id), user_id=order.user_id)
        await self._cache_order(order)
        return order

    async def get_order(
        self,
        session: AsyncSession,
        order_id: UUID,
        user_id: int,
    ) -> OrderRead | None:
        """Get order with cache lookup."""
        redis = get_redis()
        order_id_str = str(order_id)
        cached = await get_cached_order(redis, order_id_str)
        if cached is not None:
            if cached.get("user_id") != user_id:
                return None
            return OrderRead.model_validate(cached)

        order = await order_crud.get_by_id(session=session, order_id=order_id)
        if order is None or order.user_id != user_id:
            return None
        await self._cache_order(order)
        return OrderRead.model_validate(order)

    async def update_status(
        self,
        session: AsyncSession,
        order_id: str,
        user_id: int,
        status: OrderStatus,
    ) -> Order | None:
        """Update order status and invalidate cache."""
        try:
            parsed_id = UUID(order_id)
        except ValueError:
            return None

        order = await order_crud.get_by_id(session=session, order_id=parsed_id)
        if order is None or order.user_id != user_id:
            return None
        order = await order_crud.update_status(session=session, order=order, status=status)
        await self._cache_order(order)
        return order

    async def list_user_orders(self, session: AsyncSession, user_id: int) -> list[Order]:
        """List orders for a user."""
        return await order_crud.list_by_user(session=session, user_id=user_id)

    async def _cache_order(self, order: Order) -> None:
        """Cache order in Redis."""
        redis = get_redis()
        payload = OrderRead.model_validate(order).model_dump(mode="json")
        await set_cached_order(redis, order_id=str(order.id), data=payload)


order_service = OrderService()
