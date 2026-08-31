"""
app/core/security.py
--------------------
Password hashing via pwdlib and JWT token operations using PyJWT.
"""
import hashlib
import uuid
from datetime import datetime, timedelta, timezone
import jwt
from argon2.exceptions import Argon2Error, VerifyMismatchError
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.core.config import settings

# Initialize PasswordHash with Argon2 as the default hasher
_password_hasher = PasswordHash((Argon2Hasher(), ))


def get_password_hash(password: str) -> str:
    """Hash a plain text password using Argon2 via pwdlib."""
    return _password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a hashed password."""
    try:
        return _password_hasher.verify(plain_password, hashed_password)
    except (VerifyMismatchError, Argon2Error):
        return False


def _create_token(subject: str | uuid.UUID, expires_delta: timedelta, token_type: str) -> tuple[str, datetime]:
    """Internal helper: build and sign a JWT with a given lifetime and type claim."""
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
        "type": token_type,
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    naive_expire = expire.replace(tzinfo=None)
    return token, naive_expire


def create_access_token(subject: str | uuid.UUID) -> str:
    """Create a short-lived access token."""
    token, _ = _create_token(
        subject,
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        token_type="access",
    )
    return token


def create_refresh_token(subject: str | uuid.UUID) -> tuple[str, datetime]:
    """Create a long-lived refresh token and return along with expiry timestamp."""
    return _create_token(
        subject,
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        token_type="refresh",
    )


def verify_token(token: str) -> dict | None:
    """ Verify JWT token signature and return payload if valid. """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except (jwt.PyJWTError, ValueError):
        return None


def hash_refresh_token(token: str) -> str:
    """Hash a refresh token using SHA-256."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()