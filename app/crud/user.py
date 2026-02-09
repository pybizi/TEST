"""User CRUD operations."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.user import User


class UserCRUD(CRUDBase[User]):
    """CRUD for users."""

    async def get_by_email(self, session: AsyncSession, email: str) -> User | None:
        """Fetch user by email."""
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, session: AsyncSession, email: str, hashed_password: str) -> User:
        """Create a new user."""
        user = User(email=email, hashed_password=hashed_password, is_active=True)
        return await self.add(session=session, obj=user)


user_crud = UserCRUD(User)
