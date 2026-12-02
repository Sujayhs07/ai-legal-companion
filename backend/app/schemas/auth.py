"""
Authentication Pydantic Schemas.

What: Request and response contracts for registration, password login, JWT token
      payloads, current user profile (`/auth/me`), and session history (`/auth/sessions`).
Why: Validates incoming credentials and shapes typed JSON responses for the frontend.
Used by: `app/api/auth.py`.
"""

from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class UserRegister(BaseModel):
    email: str
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    full_name: str
    account_type: str = "standard"


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    account_type: str = "standard"
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserSessionResponse(BaseModel):
    id: int
    login_method: str
    ip_address: Optional[str] = None
    created_at: datetime
    expires_at: datetime
    revoked_at: Optional[datetime] = None

    class Config:
        from_attributes = True
