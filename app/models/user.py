"""
app/models/user.py
------------------
Database model for users.
"""
import uuid
from datetime import datetime, timezone
from pydantic import EmailStr, field_validator
from sqlmodel import Field, Relationship, SQLModel
from typing import Optional
from typing import TYPE_CHECKING

from app.models.refresh_token import RefreshToken # remove if it causes circular import

if TYPE_CHECKING:
    from app.models.refresh_token import RefreshToken

# --- Reusable base schemas
class UserBase(SQLModel):
    username: str | None = Field(default=None, max_length=100)
    email: EmailStr = Field(index=True, unique=True, nullable=False)
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)


class ProfileBase(SQLModel):
    bio: str | None = Field(default=None)
    phone_number: str | None = Field(default=None, max_length=20)
    avatar_url: str | None = Field(default=None, max_length=255)

# --- Database tables
class UserProfile(ProfileBase, table=True):
    """User profile database model — 1-to-1 with users."""
    __tablename__ = "user_profile" # type: ignore
    
    user_id: uuid.UUID = Field(
        foreign_key="auth_user.id",
        ondelete="CASCADE",
        primary_key=True,
        nullable=False,
    )
    # ── Relationships
    user: "User" = Relationship(back_populates="profile")


class User(UserBase, table=True):
    """User account database model."""
    __tablename__ = "auth_user" # type: ignore

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
        nullable=False,
    )
    hashed_password: str = Field(nullable=False)

    # System specific flags
    is_staff: bool = Field(
        default=False,
        nullable=False,
        description="Controls whether a user can log into the admin dashboard.",
    )
    is_superuser: bool = Field(
        default=False,
        nullable=False,
        description="Grants absolute permissions.",
    )
    date_joined: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    # ── Relationships
    profile: Optional["UserProfile"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"uselist": False, "lazy": "selectin"},
    )
    refresh_tokens: list["RefreshToken"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )

    def __repr__(self) -> str:
        return f"<User: name={self.username} email={self.email!r}>"