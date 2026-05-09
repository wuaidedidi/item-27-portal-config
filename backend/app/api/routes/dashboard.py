from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import success
from app.db.session import get_db
from app.models.user import User
from app.services.stats_service import overview_dashboard

router = APIRouter(prefix="/api/dashboard", tags=["工作台"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    data = overview_dashboard(db)
    data["current_role"] = user.role
    data["current_name"] = user.display_name
    return success(data)
