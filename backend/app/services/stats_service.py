from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.content import Banner, QuickAction
from app.models.history import AccessStat, PublishHistory, RollbackLog
from app.models.portal import Portal


def overview_dashboard(db: Session) -> dict:
    portal = db.scalar(select(Portal).order_by(Portal.id.asc()))
    today = date.today()
    total_visit = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "visit"))
    today_visit = db.scalar(
        select(func.coalesce(func.sum(AccessStat.count), 0)).where(
            AccessStat.event_type == "visit",
            AccessStat.stat_date == today,
        )
    )
    click_count = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "click"))
    read_count = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "read"))
    banner_total = db.scalar(select(func.count(Banner.id)))
    read_rate = 0 if not banner_total else round((read_count or 0) * 100 / max((db.scalar(select(func.coalesce(func.sum(Banner.exposure_count), 0))) or 1), 1), 1)
    publish_count = db.scalar(select(func.count(PublishHistory.id)))
    rollback_count = db.scalar(select(func.count(RollbackLog.id)))
    trend = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        count = db.scalar(
            select(func.coalesce(func.sum(AccessStat.count), 0)).where(
                AccessStat.event_type == "visit",
                AccessStat.stat_date == day,
            )
        )
        trend.append({"date": day.isoformat(), "value": int(count or 0)})
    role_summary = [
        {"name": "系统管理员", "value": "1"},
        {"name": "门户配置员", "value": "1"},
        {"name": "内容编辑", "value": "1"},
        {"name": "普通员工", "value": "1"},
    ]
    return {
        "cards": [
            {"label": "今日访问量", "value": str(int(today_visit or 0)), "hint": "较昨日保持稳定", "trend": "+8.4%", "icon": "Monitor", "color": "#165dff"},
            {"label": "快捷入口点击数", "value": str(int(click_count or 0)), "hint": "入口使用较集中", "trend": "+5.2%", "icon": "Pointer", "color": "#0f9d58"},
            {"label": "公告阅读率", "value": f"{read_rate}%", "hint": "横幅曝光后的阅读表现", "trend": "+3.1%", "icon": "Bell", "color": "#f59e0b"},
            {"label": "发布次数", "value": str(int(publish_count or 0)), "hint": "累计版本发布", "trend": "+1.0%", "icon": "Upload", "color": "#7c3aed"},
            {"label": "回滚次数", "value": str(int(rollback_count or 0)), "hint": "版本可恢复能力", "trend": "0", "icon": "RefreshLeft", "color": "#dc2626"},
        ],
        "portal_name": portal.brand_name if portal else "企业门户",
        "portal_slogan": portal.slogan if portal else "",
        "role_summary": role_summary,
        "trend": trend,
        "portal_cards": db.scalar(select(func.count(QuickAction.id))) or 0,
        "today_visit": int(today_visit or 0),
        "click_count": int(click_count or 0),
        "read_rate": read_rate,
        "publish_count": int(publish_count or 0),
        "rollback_count": int(rollback_count or 0),
    }
