from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import success
from app.db.session import get_db
from app.models.history import AccessStat, PublishHistory, RollbackLog
from app.models.user import User

router = APIRouter(prefix="/api/history", tags=["历史"])


@router.get("/publish")
def publish_histories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    histories = db.scalars(select(PublishHistory).order_by(desc(PublishHistory.id)).limit(30)).all()
    data = [
        {
            "id": item.id,
            "version": item.version,
            "title": item.title,
            "summary": item.summary,
            "published_by_name": item.published_by_name,
            "published_at": item.published_at.isoformat(),
            "snapshot_json": item.snapshot_json,
        }
        for item in histories
    ]
    return success(data)


@router.get("/access")
def access_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stats = db.scalars(select(AccessStat).order_by(desc(AccessStat.id)).limit(50)).all()
    data = [
        {
            "stat_date": item.stat_date.isoformat(),
            "event_type": item.event_type,
            "target_type": item.target_type,
            "target_key": item.target_key,
            "target_title": item.target_title,
            "count": item.count,
        }
        for item in stats
    ]
    return success(data)


@router.get("/rollback")
def rollback_logs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    logs = db.scalars(select(RollbackLog).order_by(desc(RollbackLog.id)).limit(30)).all()
    data = [
        {
            "id": item.id,
            "entity_type": item.entity_type,
            "entity_key": item.entity_key,
            "from_version": item.from_version,
            "to_version": item.to_version,
            "reason": item.reason,
            "operator_name": item.operator_name,
            "created_at": item.created_at.isoformat(),
        }
        for item in logs
    ]
    return success(data)
