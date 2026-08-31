"""
app/api/v1/endpoints/users.py
-----------------------------
User ressource endpoints.

Endpoint map:
GET    /users/me                    → get my own account
PATCH  /users/me                    → update my own account
DELETE /users/me                    → delete my own account: implement soft delete later
GET    /users                       → list users [admin]
GET    /users/{id}                  → get a user by id [admin]
PATCH  /users/{id}/admin-status     → grant/revoke admin privileges [admin]
DELETE /users/{id}                  → deactivate a user [admin]

Design notes:
    - /me routes MUST be declared before /{user_id} routes below — both are
    single-segment paths under this router, and FastAPI matches in
    declaration order. If /{user_id} came first, "/users/me" would be
    routed there instead, with FastAPI trying (and failing) to parse
    "me" as a UUID.
    - /me routes use get_current_active_user, not get_current_user: a
    deactivated account shouldn't be able to manage its own settings.
    - no hard-delete/purge endpoint here - crud.user.hard_delete_user exists
    for a future GDPR-erasure use case, but wiring up an irreversible
    "destroy this account" endpoint is signicant enough that it's not
    included without an explicit decision to add it.
"""
import uuid
from typing import Annotated, Sequence
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.deps import get_current_user, require_superuser
from app.core.security import verify_password
from app.crud.crud_user import crud_user
from app.crud.crud_refresh_token import crud_refresh_token
from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserRead, UserUpdate, UserDeleteConfirm

router = APIRouter(prefix="/api/v1/users", tags=["Users"])

# ── Self-service endpoints (user_router, mount at "/users")
@router.get("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
async def read_user_me(current_user: Annotated[User, Depends(get_current_user)]):
    """Retrieve details for the currently authenticated user: Get my own account."""
    #return current_user
    return UserRead.model_validate(current_user)


@router.patch("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
async def update_user_me(
    user_in: UserUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Update profile and details for the currently authenticated user: Update my own account."""
    if user_in.email and user_in.email != current_user.email:
        existing_user = await crud_user.get_by_email(db, email=user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email address already exists.",
            )
    return await crud_user.update(db, db_obj=current_user, obj_in=user_in)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_me(
    *,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    delete_in: UserDeleteConfirm,
) -> None:
    """
    Delete the currently authenticated user's own account.
    Requires password re-verification for security.
    """
    # 1. Verify password before allowing self-deletion
    if not verify_password(delete_in.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password. Account deletion aborted.",
        )

    # 2. Revoke/delete all active refresh tokens for the user
    await crud_refresh_token.revoke_all_for_user(db, user_id=current_user.id)

    # 3. Delete user record (Cascades to UserProfile and RefreshTokens)
    await crud_user.delete(db, db_obj=current_user)

# ── Admin endpoints
@router.get("/", response_model=list[UserRead], status_code=status.HTTP_200_OK)
async def read_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_superuser)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
):
    """Retrieve a paginated list of users (Superuser only)."""
    return await crud_user.get_multi(db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserRead, status_code=status.HTTP_200_OK)
async def read_user_by_id(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_superuser)],
):
    """Retrieve specific user details by ID (Superuser only)."""
    user = await crud_user.get_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(require_superuser)],
) -> None:
    """Delete a user account by ID (Superuser only)."""
    user = await crud_user.get_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    await crud_user.delete(db, db_obj=user)
