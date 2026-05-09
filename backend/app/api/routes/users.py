from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.core.exceptions import AppError
from app.core.response import success
from app.core.security import hash_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.users import UserAdminUpdateRequest
from app.services.user_service import admin_update_user

router = APIRouter(prefix="/api/users", tags=["用户管理"])


@router.get("")
def list_users(db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin"))):
    items = db.scalars(select(User).order_by(desc(User.id))).all()
    data = []
    for item in items:
        data.append(
            {
                "id": item.id,
                "username": item.username,
                "display_name": item.display_name,
                "role": item.role,
                "status": item.status,
                "email": item.email,
                "phone": item.phone,
                "department": item.department,
                "created_at": item.created_at.isoformat(),
            }
        )
    return success(data)


@router.post("")
def create_user(payload: dict, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin"))):
    username = payload.get("username")
    password = payload.get("password") or "123456"
    display_name = payload.get("display_name")
    if not username or not display_name:
        raise AppError("用户名和姓名不能为空")
    exists = db.scalar(select(User).where(User.username == username))
    if exists:
        raise AppError("用户名已存在")
    new_user = User(
        username=username,
        password_hash=hash_password(password),
        role=payload.get("role") or "employee",
        status=payload.get("status") or "active",
        display_name=display_name,
        email=payload.get("email"),
        phone=payload.get("phone"),
        department=payload.get("department"),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return success({"id": new_user.id}, "用户已创建")


@router.put("/{user_id}")
def update_user(user_id: int, payload: UserAdminUpdateRequest, db: Session = Depends(get_db), current: User = Depends(require_roles("system_admin"))):
    target = db.get(User, user_id)
    if not target:
        raise AppError("未找到对应用户", 404, 404)
    admin_update_user(current, target, payload)
    db.commit()
    db.refresh(target)
    return success({"id": target.id}, "用户信息已更新")
