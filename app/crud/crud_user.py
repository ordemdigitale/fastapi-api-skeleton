"""
app/crud/crud_user.py
---------------------
CRUD operations for the User ressource.
"""
import uuid
from datetime import datetime, timezone
from collections.abc import Sequence
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.security import get_password_hash
from app.models.user import User, Role
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser:
    # ── READ
    async def get_by_id(self, db: AsyncSession, user_id: uuid.UUID) -> User | None:
        """GET a single user by its ID."""
        statement = select(User).where(User.id == user_id).options(selectinload(User.roles))
        result = await db.exec(statement)
        return result.first()

    # ── WRITE
    async def create(self, db: AsyncSession, obj_in: UserCreate) -> User:
        db_obj = User(
            email=obj_in.email,
            hashed_password=get_password_hash(obj_in.password),
            full_name=obj_in.full_name,
        )
        if obj_in.role_ids:
            statement = select(Role).where(Role.id.in_(obj_in.role_ids)) # Fix it if it returns runtime errors
            roles_result = await db.exec(statement)
            db_obj.roles = list(roles_result.all())

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        # Re-fetch with eager loaded relationships to avoid greenlet/async load errors
        return await self.get_by_id(db, db_obj.id) # type: ignore
crud_user = CRUDUser()