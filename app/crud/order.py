"""Order CRUD operations."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.order import Order, OrderStatus


class OrderCRUD(CRUDBase[Order]):
    """CRUD for orders."""

    async def get_by_id(self, session: AsyncSession, order_id: UUID) -> Order | None:
        """Fetch order by ID."""
        result = await session.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()

    async def list_by_user(self, session: AsyncSession, user_id: int) -> list[Order]:
        """List orders by user."""
        result = await session.execute(select(Order).where(Order.user_id == user_id))
        return list(result.scalars().all())

    async def create(
        self,
        session: AsyncSession,
        user_id: int,
        items: list[dict],
        total_price: float,
    ) -> Order:
        """Create an order."""
        order = Order(user_id=user_id, items=items, total_price=total_price)
        return await self.add(session=session, obj=order)

    async def update_status(
        self,
        session: AsyncSession,
        order: Order,
        status: OrderStatus,
    ) -> Order:
        """Update order status."""
        order.status = status
        return await self.add(session=session, obj=order)


order_crud = OrderCRUD(Order)
