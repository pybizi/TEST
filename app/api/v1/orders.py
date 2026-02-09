"""Order endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session, get_current_user
from app.schemas.order import OrderCreate, OrderRead, OrderStatusUpdate
from app.schemas.user import UserRead
from app.services.order import order_service

router = APIRouter(tags=["orders"])


@router.post("/orders/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
    payload: OrderCreate,
    session: AsyncSession = Depends(db_session),
    current_user: UserRead = Depends(get_current_user),
) -> OrderRead:
    """Create a new order for current user."""
    order = await order_service.create_order(session=session, user_id=current_user.id, data=payload)
    return OrderRead.model_validate(order)


@router.get("/orders/{order_id}/", response_model=OrderRead)
async def get_order(
    order_id: UUID,
    session: AsyncSession = Depends(db_session),
    current_user: UserRead = Depends(get_current_user),
) -> OrderRead:
    """Get order by ID with cache."""
    order = await order_service.get_order(session=session, order_id=order_id, user_id=current_user.id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.patch("/orders/{order_id}/", response_model=OrderRead)
async def update_order_status(
    order_id: UUID,
    payload: OrderStatusUpdate,
    session: AsyncSession = Depends(db_session),
    current_user: UserRead = Depends(get_current_user),
) -> OrderRead:
    """Update order status and invalidate cache."""
    order = await order_service.update_status(
        session=session,
        order_id=str(order_id),
        user_id=current_user.id,
        status=payload.status,
    )
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return OrderRead.model_validate(order)


@router.get("/orders/user/{user_id}/", response_model=list[OrderRead])
async def list_user_orders(
    user_id: int,
    session: AsyncSession = Depends(db_session),
    current_user: UserRead = Depends(get_current_user),
) -> list[OrderRead]:
    """List orders for a user."""
    if user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    orders = await order_service.list_user_orders(session=session, user_id=user_id)
    return [OrderRead.model_validate(order) for order in orders]
