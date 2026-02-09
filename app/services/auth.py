"""Authentication service."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.crud.user import user_crud
from app.models.user import User


async def authenticate_user(session: AsyncSession, email: str, password: str) -> User | None:
    """Validate user credentials."""
    user = await user_crud.get_by_email(session=session, email=email)
    if user is None or not verify_password(password, user.hashed_password):
        return None
    return user


__all__ = ["authenticate_user", "create_access_token", "hash_password"]
