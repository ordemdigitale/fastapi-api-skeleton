"""
app/crud/crud_user.py
---------------------
User ressource CRUD operations.
"""
import uuid
from collections.abc import Sequence
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.security import get_password_hash
from app.models.user import User, UserProfile
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser:
    # ── READ
    async def get_by_id(self, db: AsyncSession, user_id: uuid.UUID) -> User | None:
        """GET a single user by its ID."""
        statement = select(User).where(User.id == user_id).options(selectinload(User.profile))
        result = await db.exec(statement)
        return result.first()

    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        """GET a single user by its email."""
        statement = select(User).where(User.email == email).options(selectinload(User.profile))
        result = await db.exec(statement)
        return result.first()

    async def get_multi(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> Sequence[User]:
        """GET all users."""
        statement = select(User).offset(skip).limit(limit).options(selectinload(User.profile))
        result = await db.exec(statement)
        return result.all()

    # ── WRITE
    async def create(self, db: AsyncSession, obj_in: UserCreate) -> User:
        db_user = User(
            email=obj_in.email,
            username=obj_in.username,
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            hashed_password=get_password_hash(obj_in.password),
        )
        if obj_in.profile:
            db_user.profile = UserProfile(**obj_in.profile.model_dump())

        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        # Re-fetch with eager loaded relationships to avoid greenlet/async load errors
        return await self.get_by_id(db, db_user.id) # type: ignore

    async def update(self, db: AsyncSession, db_obj: User, obj_in: UserUpdate) -> User:
        update_data = obj_in.model_dump(exclude_unset=True)

        if "password" in update_data and update_data["password"]:
            db_obj.hashed_password = get_password_hash(update_data.pop("password"))

        profile_data = update_data.pop("profile", None)
        if profile_data:
            if db_obj.profile:
                for field, val in profile_data.items():
                    setattr(db_obj.profile, field, val)
            else:
                db_obj.profile = UserProfile(**profile_data, user_id=db_obj.id)

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return await self.get_by_id(db, db_obj.id) # type: ignore

    async def delete(self, db: AsyncSession, db_obj: User) -> None:
        await db.delete(db_obj)
        await db.commit()

crud_user = CRUDUser()