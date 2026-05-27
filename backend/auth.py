from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECRET_KEY = os.getenv("AUTH_SECRET", "interviewhub-secret-change-me")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
INVITE_CODE = os.getenv("INVITE_CODE", "")

security = HTTPBearer(auto_error=False)


def create_token(is_admin: bool = False, expires_hours: int = 72) -> str:
    payload = {
        "is_admin": is_admin,
        "exp": datetime.now(timezone.utc) + timedelta(hours=expires_hours),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def verify_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None


def check_password(password: str) -> tuple[bool, bool]:
    """Returns (valid, is_admin)."""
    if password == ADMIN_PASSWORD:
        return True, True
    if INVITE_CODE and password == INVITE_CODE:
        return True, False
    return False, False


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> dict:
    if not credentials:
        return {"is_admin": False}
    payload = verify_token(credentials.credentials)
    if not payload:
        return {"is_admin": False}
    return payload


async def require_admin(
    user: dict = Depends(get_current_user),
) -> dict:
    if not user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return user
