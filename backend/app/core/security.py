"""
Cryptographic Password Hashing & JWT Token Utilities.

What: Wraps `bcrypt` for password hashing/verification and `python-jose` for signing
      and verifying HS256 JWT access tokens with unique `jti` session IDs.
Why: Keeps credential verification and token creation isolated from API routes and
     embeds a `jti` claim so individual login sessions can be tracked and revoked in DB.
Used by: `app/api/auth.py`, `app/api/deps.py`, and `app/core/init_db.py`.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional, Union
from jose import jwt
import bcrypt
from app.core.config import settings


def get_password_hash(password: str) -> str:
    """Hashes a plaintext password with a random bcrypt salt for safe DB storage."""
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Constant-time comparison of a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False


def create_access_token(
    subject: Union[str, Any],
    expires_delta: Optional[timedelta] = None,
    jti: Optional[str] = None,
) -> str:
    """Signs a JWT containing user ID (`sub`), expiration (`exp`), and session ID (`jti`)."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "jti": jti or uuid.uuid4().hex,
    }
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decodes and validates an HS256 JWT; returns None if expired, tampered, or malformed."""
    try:
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return decoded
    except Exception:
        return None
