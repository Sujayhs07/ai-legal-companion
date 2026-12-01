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
