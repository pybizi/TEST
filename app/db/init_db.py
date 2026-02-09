"""Database initialization helpers."""

from app.db.base import Base
from app.db.session import engine
from app.models import order, user  # noqa: F401


async def init_db() -> None:
    """Initialize database metadata."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
