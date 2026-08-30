"""
app/core/security.py
--------------------
Security utilities including password hashing and verification.
"""
import hashlib
from argon2.exceptions import Argon2Error, VerifyMismatchError
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib import PasswordHash

# Initialize PasswordHash with Argon2 as the default hasher
_password_hasher = PasswordHash((Argon2Hasher(), ))

def get_password_hash(password: str) -> str:
    """Hash a plain text password using Argon2 via pwdlib."""
    return _password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a hashed password."""
    try:
        return _password_hasher.verify(plain_password, hashed_password)
    except VerifyMismatchError:
        return False
    except Argon2Error:
        return False


def hash_refresh_token(token: str) -> str:
    """Hash a refresh token using SHA-256."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()