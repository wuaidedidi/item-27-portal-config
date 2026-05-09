from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import success
from app.db.session import get_db
from app.models.content import Banner
from app.models.history import AccessStat
from app.models.user import User

router = APIRouter(prefix="/api/stats", tags=["访问统计"])


@router.post("/track")
def track(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event_type = payload.get("event_type") or "click"
    target_type = payload.get("target_type") or "portal"
    target_key = payload.get("target_key")
    target_title = payload.get("target_title")
    today = date.today()
    stat = db.scalar(
        select(AccessStat).where(
            AccessStat.stat_date == today,
            AccessStat.event_type == event_type,
            AccessStat.target_type == target_type,
            AccessStat.target_key == target_key,
            AccessStat.user_id == user.id,
        )
    )
    if stat:
        stat.count += 1
    else:
        db.add(
            AccessStat(
                stat_date=today,
                event_type=event_type,
                target_type=target_type,
                target_key=target_key,
                target_title=target_title,
                user_id=user.id,
                count=1,
            )
        )
    if target_type == "banner" and target_key:
        banner = db.scalar(select(Banner).where(Banner.content_key == target_key))
        if banner:
            if event_type == "read":
                banner.read_count += 1
            if event_type in {"visit", "exposure"}:
                banner.exposure_count += 1
    db.commit()
    return success(None, "已记录")
