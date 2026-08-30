"""
app/schemas/auth.py
-------------------
Schemas for authentication flow including token generation and refresh.

No Base/Create/Update/Read ladder here:
these aren't a persisted resource with its own table - they're just the
request/response shapes for endpoints/auth.py's token-issuing endpoints.
"""
from sqlmodel import Field, SQLModel


class Token(SQLModel):
    """Response shape for register/login/refresh - a fresh token pair."""
    access_token: str
    refresh_token: str
    token_type: str


class RefreshTokenRequest(SQLModel):
    """Request body for auth/refresh and auth/logout - the refresh token in question."""
    refresh_token: str = Field(min_length=1)
