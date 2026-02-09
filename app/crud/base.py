"""Base CRUD helpers."""

from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")


class CRUDBase(Generic[ModelType]):
    """Simple CRUD base class."""

    def __init__(self, model: type[ModelType]) -> None:
        self.model = model

    async def add(self, session: AsyncSession, obj: ModelType) -> ModelType:
        """Persist and refresh model instance."""
        session.add(obj)
        await session.commit()
        await session.refresh(obj)
        return obj
