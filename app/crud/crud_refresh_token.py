"""
app/crud/crud_refresh_token.py
------------------------------
Data access layer for refresh token persistence and invalidation.
"""
import uuid
from datetime import datetime, timezone
from sqlmodel import select, delete
from sqlmodel.ext.asyncio.session import AsyncSession

#from sqlalchemy import delete, select, update

from app.core.security import hash_refresh_token
from app.models.refresh_token import RefreshToken


class CRUDRefreshToken:
    async def create(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        token: str,
        expires_at: datetime,
    ) -> RefreshToken:
        db_obj = RefreshToken(
            user_id=user_id,
            token_hash=hash_refresh_token(token),
            expires_at=expires_at,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_by_token(self, db: AsyncSession, token: str) -> RefreshToken | None:
        statement = select(RefreshToken).where(RefreshToken.token_hash == token)
        result = await db.exec(statement)
        return result.first()

    async def revoke(self, db: AsyncSession, db_obj: RefreshToken) -> RefreshToken:
        db_obj.is_revoked = True
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def revoke_all_for_user(self, db: AsyncSession, user_id: uuid.UUID) -> None:
        statement = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked == False,
        )
        result = await db.exec(statement)
        tokens = result.all()
        for t in tokens:
            t.is_revoked = True
            db.add(t)
        await db.commit()

    async def delete_expired_tokens(self, db: AsyncSession) -> int:
        """
        Bulk-delete tokens past their expires_at date.
        Designed for a periodic cleanup background job (e.g.: Celery, APScheduler).
        """
        now = datetime.now(timezone.utc)
        statement = delete(RefreshToken).where(RefreshToken.expires_at < now)
        result = await db.exec(statement)
        await db.commit()
        return result.rowcount or 0
    
crud_refresh_token = CRUDRefreshToken()
