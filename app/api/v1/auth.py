"""Authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.crud.user import user_crud
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth import authenticate_user, create_access_token, hash_password

router = APIRouter(tags=["auth"])


@router.post("/register/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    payload: UserCreate,
    session: AsyncSession = Depends(db_session),
) -> UserRead:
    """Register a new user."""
    existing = await user_crud.get_by_email(session=session, email=payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = await user_crud.create(
        session=session,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    return UserRead.model_validate(user)


@router.post("/token/", response_model=Token)
async def issue_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(db_session),
) -> Token:
    """Issue JWT access token using OAuth2 password flow."""
    user = await authenticate_user(session=session, email=form_data.username, password=form_data.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    token = create_access_token(subject=user.email)
    return Token(access_token=token, token_type="bearer")
