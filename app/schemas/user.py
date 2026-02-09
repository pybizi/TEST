"""User schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Shared user fields."""

    email: EmailStr


class UserCreate(UserBase):
    """User creation payload."""

    password: str = Field(min_length=8)


class UserRead(UserBase):
    """User response model."""

    id: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
