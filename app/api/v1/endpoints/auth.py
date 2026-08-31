"""
app/api/v1/endpoints/auth.py
----------------------------
Authentication endpoints supporting Register, Login, Token Refresh (with rotation), and Logout.
"""
from datetime import datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.deps import get_current_user
from app.core.security import create_access_token, create_refresh_token, verify_password, verify_token, get_password_hash
from app.crud.crud_refresh_token import crud_refresh_token
from app.crud.crud_user import crud_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserRead, UserCreate
from app.schemas.token import Token, TokenRefreshRequest

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(*, db: Annotated[AsyncSession, Depends(get_db)], user_in: UserCreate):
    """Register a new user through the auth module."""
    existing_user = await crud_user.get_by_email(db, email=user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        )
    return await crud_user.create(db, obj_in=user_in)


@router.post("/login", response_model=Token)
async def login(
    db: Annotated[AsyncSession, Depends(get_db)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """Authenticate user credentials and issue an access token + persisted refresh token."""
    user = await crud_user.get_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password.",
        )

    # Issue access and refresh tokens
    access_token = create_access_token(user.id)
    raw_refresh_token, expires_at = create_refresh_token(user.id)

    # Persist refresh token to DB
    await crud_refresh_token.create(
        db,
        user_id=user.id,
        token=raw_refresh_token,
        expires_at=expires_at,
    )
    
    return Token(
        access_token=access_token,
        refresh_token=raw_refresh_token,
        token_type="bearer",
    )


@router.post("/refresh", response_model=Token)
async def refresh(
    refresh_in: TokenRefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> Token:
    """Exchange a valid refresh token for a new pair (Refresh Token Rotation)."""
    payload = verify_token(refresh_in.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    db_token = await crud_refresh_token.get_by_token(db, token=refresh_in.refresh_token)
    if not db_token or db_token.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or revoked.",
        )

    if db_token.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
        )

    # Revoke used refresh token (Token Rotation)
    await crud_refresh_token.revoke(db, db_obj=db_token)

    # Generate new token pair
    new_access_token = create_access_token(db_token.user_id)
    new_refresh_token, new_expires_at = create_refresh_token(db_token.user_id)

    # Persist new refresh token
    await crud_refresh_token.create(
        db,
        user_id=db_token.user_id,
        token=new_refresh_token,
        expires_at=new_expires_at,
    )
    
    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


@router.post("/logout",status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    refresh_in: TokenRefreshRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_db)],
) -> None:
    """Revoke a specific refresh token to log out current session."""
    db_token = await crud_refresh_token.get_by_token(db, token=refresh_in.refresh_token)
    if db_token and db_token.user_id == current_user.id:
        await crud_refresh_token.revoke(db, db_obj=db_token)


"""@router.post(
    "/logout-all",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Log out of all sessions",
)
async def logout_all(db: DBDep, current_user: CurrentUser):
    await refresh_token_crud.revoke_all_tokens_for_user(db, current_user.id)
    await db.commit()"""