from __future__ import annotations

from datetime import datetime, timezone

from app.core.exceptions import AppError
from app.core.security import hash_password, verify_password
from app.models.user import User


def user_info_payload(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "role": user.role,
        "status": user.status,
        "email": user.email,
        "phone": user.phone,
        "department": user.department,
        "avatar_url": user.avatar_url,
    }


def update_profile(user: User, payload) -> User:
    user.display_name = payload.display_name
    user.email = payload.email
    user.phone = payload.phone
    user.department = payload.department
    user.avatar_url = payload.avatar_url
    return user


def change_password(user: User, old_password: str, new_password: str) -> User:
    if not verify_password(old_password, user.password_hash):
        raise AppError("原密码不正确")
    user.password_hash = hash_password(new_password)
    return user


def admin_update_user(current: User, target: User, payload) -> User:
    if target.id == current.id and (payload.role != current.role or payload.status != current.status):
        raise AppError("不能修改自己的角色或状态")
    if target.username == "admin":
        payload.role = "system_admin"
        payload.status = "active"
    target.display_name = payload.display_name
    target.email = payload.email
    target.phone = payload.phone
    target.department = payload.department
    target.role = payload.role
    target.status = payload.status
    return target
