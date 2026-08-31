"""
app/schemas/user.py
-------------------
Schemas for user-related data validation and serialization.
"""
import uuid
from datetime import datetime
from pydantic import EmailStr, field_validator
from sqlmodel import Field, SQLModel

from app.models.user import ProfileBase, UserBase


class ProfileCreate(ProfileBase):
    pass


class ProfileRead(ProfileBase):
   pass


class ProfileUpdate(SQLModel):
    bio: str | None = None
    phone_number: str | None = Field(default=None, max_length=20)
    avatar_url: str | None = Field(default=None, max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=90)
    profile: ProfileCreate | None = None

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, v: str) -> str:
        return v.lower()


class UserRead(UserBase):
    id: uuid.UUID
    is_staff: bool
    is_superuser: bool # do not expose this field in production. Can use a separate schema for admin users if needed.
    date_joined: datetime
    profile: ProfileRead | None = None


class UserUpdate(SQLModel):
    username: str | None = Field(default=None, max_length=100)
    email: EmailStr | None = None # handle email change with caution, may require re-verification
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=90)
    profile: ProfileRead | None = None


class UserDeleteConfirm(SQLModel):
    current_password: str