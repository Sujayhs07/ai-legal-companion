"""
Authentication & Session Management API Router (`/api/v1/auth`).

What: Handles citizen registration (`/register`), credential login (`/login`),
      explicit evaluator login (`/demo-login`), session revocation (`/logout`),
      session audit listing (`/sessions`), and current profile lookup (`/me`).
Why: Stores every account and issued token (`UserSession`) in the database so
     logins are auditable and sign-outs invalidate the token server-side.
Used by: Mounted in `main.py`; called by `frontend/src/lib/api.ts` (`AuthPage`, `AuthProvider`).
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)
from app.models.user import User, UserSession
from app.schemas.auth import Token, UserLogin, UserRegister, UserResponse, UserSessionResponse
from app.api.deps import get_current_user, oauth2_scheme

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _issue_session_token(
    user: User,
    login_method: str,
    request: Request,
    db: Session,
) -> Token:
    """Creates a `UserSession` DB row, updates `last_login_at`, and returns a signed JWT."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    jti = uuid.uuid4().hex

    session = UserSession(
        user_id=user.id,
        token_jti=jti,
        login_method=login_method,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        created_at=now,
        expires_at=expires_at,
    )
    user.last_login_at = now
    db.add(session)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id, jti=jti)
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        account_type=user.account_type,
    )


@router.post("/register", response_model=Token)
def register(user_in: UserRegister, request: Request, db: Session = Depends(get_db)):
    """Registers a new citizen account in the `users` table and opens an authenticated session."""
    normalized_email = user_in.email.strip().lower()
    if "@" not in normalized_email or "." not in normalized_email.split("@")[-1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a valid email address."
        )
    if len(user_in.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long."
        )
    if not user_in.full_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Full name cannot be empty."
        )
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )
    
    hashed_pwd = get_password_hash(user_in.password)
    user = User(
        email=normalized_email,
        hashed_password=hashed_pwd,
        full_name=user_in.full_name.strip(),
        account_type="standard",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return _issue_session_token(user=user, login_method="register", request=request, db=db)


@router.post("/login", response_model=Token)
def login(user_in: UserLogin, request: Request, db: Session = Depends(get_db)):
    """Authenticates an existing user via email/password and records a `password` session in DB."""
    normalized_email = user_in.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive."
        )

    return _issue_session_token(user=user, login_method="password", request=request, db=db)


@router.post("/demo-login", response_model=Token)
def demo_login(request: Request, db: Session = Depends(get_db)):
    """Signs into the seeded Demo Account (`citizen@lexora.legal`) when explicitly clicked on `/auth`."""
    user = db.query(User).filter(User.email == "citizen@lexora.legal").first()
    if not user:
        user = User(
            email="citizen@lexora.legal",
            hashed_password=get_password_hash("lexora2026"),
            full_name="Citizen Evaluator",
            account_type="demo",
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return _issue_session_token(user=user, login_method="demo", request=request, db=db)


@router.post("/logout")
def logout(
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Revokes the active JWT session (`revoked_at`) in `user_sessions` so the token cannot be reused."""
    payload = decode_access_token(token) if token else None
    jti = payload.get("jti") if payload else None
    if jti:
        session = (
            db.query(UserSession)
            .filter(UserSession.token_jti == jti, UserSession.user_id == current_user.id)
            .first()
        )
        if session and not session.revoked_at:
            session.revoked_at = datetime.now(timezone.utc)
            db.commit()
    return {"message": "Signed out successfully."}


@router.get("/sessions", response_model=List[UserSessionResponse])
def list_my_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Returns the 20 most recent login sessions recorded in DB for the authenticated user."""
    return (
        db.query(UserSession)
        .filter(UserSession.user_id == current_user.id)
        .order_by(UserSession.created_at.desc())
        .limit(20)
        .all()
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the authenticated user's profile; used by frontend `AuthProvider` to verify tokens."""
    return current_user
