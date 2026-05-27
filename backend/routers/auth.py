from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..auth import check_password, create_token, get_current_user
from ..models import LoginRequest, LoginResponse, UserInfo

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(req: LoginRequest):
    valid, is_admin = check_password(req.password)
    if not valid:
        raise HTTPException(status_code=401, detail="密码错误")
    token = create_token(is_admin=is_admin)
    return LoginResponse(token=token, is_admin=is_admin)


@router.get("/me", response_model=UserInfo)
async def me(user: dict = Depends(get_current_user)):
    return UserInfo(is_admin=user.get("is_admin", False))
