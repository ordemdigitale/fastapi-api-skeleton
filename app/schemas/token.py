"""
app/schemas/token.py
--------------------
Schemas for token creation, refresh, and payload representation.
"""
import uuid
from datetime import datetime
from sqlmodel import SQLModel


class Token(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(SQLModel):
    refresh_token: str


class TokenPayload(SQLModel):
    sub: uuid.UUID | None = None
    type: str | None = None