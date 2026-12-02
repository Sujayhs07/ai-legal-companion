"""
User & Authentication Session ORM Models.

What: Defines the `users` table (citizen & demo accounts) and `user_sessions` table
      (login audit trail, JWT `jti` mapping, and logout revocation timestamps).
Why: Isolates uploaded documents, chat logs, and PDF reports per user and allows
     explicit server-side session revocation when a user signs out.
Used by: `app/api/auth.py`, `app/api/deps.py`, `app/core/init_db.py`, and `models/document.py`.
"""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class User(Base):
    """Registered citizen account or seeded Demo Account (`account_type='demo'`)."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    account_type = Column(String, default="standard", nullable=False)  # standard | demo
    is_active = Column(Boolean, default=True, nullable=False)
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("GeneratedReport", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")


class UserSession(Base):
    """Tracks each issued JWT login session (`demo`, `password`, or `register`) for audit and revocation."""
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_jti = Column(String, unique=True, index=True, nullable=False)
    login_method = Column(String, nullable=False)  # demo | password | register
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="sessions")
