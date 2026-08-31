"""
app/models/refresh_token.py
---------------------------
Database model for managing persisted refresh tokens and session revocation.
"""
import uuid
from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User

class RefreshTokenBase(SQLModel):
    token_hash: str = Field(index=True, unique=True, nullable=False)
    expires_at: datetime = Field(nullable=False)
    is_revoked: bool = Field(default=False, nullable=False)


class RefreshToken(RefreshTokenBase, table=True):
    """RefreshToken database model — for session revocation & rotation."""
    __tablename__ = "refresh_tokens" # type: ignore

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
        nullable=False,
    )
    user_id: uuid.UUID = Field(
        foreign_key="auth_user.id",
        ondelete="CASCADE",
        nullable=False,
        index=True,
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )

    user: "User" = Relationship(back_populates="refresh_tokens")