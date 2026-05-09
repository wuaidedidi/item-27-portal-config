from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import success
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, MeUpdateRequest, PasswordUpdateRequest, RegisterRequest
from app.services.user_service import change_password, update_profile, user_info_payload

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where(User.username == payload.username))
    if exists:
        return {"code": 400, "message": "用户名已存在", "data": None}
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        role="employee",
        status="active",
        display_name=payload.display_name,
        email=str(payload.email) if payload.email else None,
        phone=payload.phone,
        department=payload.department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(str(user.id))
    return success({"access_token": token, "user": user_info_payload(user)}, "注册成功")


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == payload.username))
    if not user or not verify_password(payload.password, user.password_hash):
        return {"code": 400, "message": "用户名或密码不正确", "data": None}
    if user.status != "active":
        return {"code": 400, "message": "账号已被停用", "data": None}
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    token = create_access_token(str(user.id))
    return success({"access_token": token, "token_type": "bearer", "user": user_info_payload(user)})


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return success(user_info_payload(user))


@router.put("/me")
def update_me(payload: MeUpdateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    update_profile(user, payload)
    db.commit()
    db.refresh(user)
    return success(user_info_payload(user), "个人资料已更新")


@router.put("/me/password")
def update_password(payload: PasswordUpdateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    change_password(user, payload.old_password, payload.new_password)
    db.commit()
    return success(None, "密码已更新")
