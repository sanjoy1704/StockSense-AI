"""
Security & Authentication Layer
Implements bcrypt password hashing, JWT token generation, and FastAPI security dependencies.
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import User

# Security Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "stocksense-ai-super-secret-production-jwt-key-change-in-env-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

security_bearer = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    """
    Hash a plain text password using bcrypt.
    """
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a stored bcrypt hash.
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except Exception:
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT access token.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT access token.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer),
    db: Session = Depends(get_db)
) -> User:
    """
    FastAPI dependency to authenticate requests via Bearer JWT.
    """
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in or provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token subject missing.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated.",
        )

    return user

async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    FastAPI dependency to optionally authenticate a user if token is provided.
    """
    if not credentials or not credentials.credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None

async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    FastAPI dependency ensuring the authenticated user has admin (superuser) privileges.
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required."
        )
    return current_user

def ensure_default_admin(db: Session) -> None:
    """
    Deactivate the legacy default admin@stocksense.ai account (unless explicitly enabled via ADMIN_EMAIL)
    and promote/bootstrap the configured administrator email (ADMIN_EMAIL / sanjoyman81@gmail.com).
    """
    admin_email = os.getenv("ADMIN_EMAIL", "sanjoyman81@gmail.com").strip()
    admin_username = os.getenv("ADMIN_USERNAME", "sanjoy_admin").strip()
    admin_password = os.getenv("ADMIN_PASSWORD", "").strip()
    admin_full_name = os.getenv("ADMIN_FULL_NAME", "Sanjoy Mandal").strip()

    # Deactivate legacy local admin@stocksense.ai unless explicitly configured as ADMIN_EMAIL
    if admin_email.lower() != "admin@stocksense.ai":
        legacy_admin = db.query(User).filter(User.email == "admin@stocksense.ai").first()
        if legacy_admin and (legacy_admin.is_superuser or legacy_admin.is_active):
            legacy_admin.is_superuser = False
            legacy_admin.is_active = False
            db.commit()

    if not admin_email:
        return

    existing = db.query(User).filter(User.email.ilike(admin_email)).first()
    if existing:
        if not existing.is_superuser or not existing.is_active:
            existing.is_superuser = True
            existing.is_active = True
            db.commit()
        return

    # Only auto-create a brand new admin row if ADMIN_PASSWORD is explicitly provided
    if admin_password:
        admin_user = User(
            email=admin_email,
            username=admin_username,
            full_name=admin_full_name,
            hashed_password=hash_password(admin_password),
            is_active=True,
            is_superuser=True,
        )
        db.add(admin_user)
        db.commit()
