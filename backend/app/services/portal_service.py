from __future__ import annotations

import json
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.content import Banner, NavigationItem, PortalCard, QuickAction
from app.models.history import AccessStat, PublishHistory, RollbackLog
from app.models.portal import Portal
from app.models.user import User


def _content_prefix(entity_type: str) -> str:
    return {
        "card": "card",
        "quick_action": "quick",
        "banner": "banner",
        "navigation": "nav",
        "portal": "portal",
    }[entity_type]


def get_active_portal(db: Session) -> Portal:
    portal = db.scalar(select(Portal).order_by(Portal.id.asc()))
    if not portal:
        raise AppError("未找到门户配置", 404, 404)
    return portal


def portal_payload(db: Session, portal: Portal, role: str | None = None) -> dict:
    cards = db.scalars(select(PortalCard).where(PortalCard.portal_id == portal.id).order_by(PortalCard.sort_order.asc(), PortalCard.id.asc())).all()
    actions = db.scalars(select(QuickAction).where(QuickAction.portal_id == portal.id).order_by(QuickAction.sort_order.asc(), QuickAction.id.asc())).all()
    banners = db.scalars(select(Banner).where(Banner.portal_id == portal.id).order_by(Banner.sort_order.asc(), Banner.id.asc())).all()
    navs = db.scalars(select(NavigationItem).where(NavigationItem.portal_id == portal.id).order_by(NavigationItem.sort_order.asc(), NavigationItem.id.asc())).all()
    visit_count = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "visit"))
    click_count = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "click"))
    read_count = db.scalar(select(func.coalesce(func.sum(AccessStat.count), 0)).where(AccessStat.event_type == "read"))
    return {
        "portal": {
            "id": portal.id,
            "brand_name": portal.brand_name,
            "slogan": portal.slogan,
            "intro": portal.intro,
            "hero_tagline": portal.hero_tagline,
            "primary_color": portal.primary_color,
            "accent_color": portal.accent_color,
            "layout_mode": portal.layout_mode,
            "theme_mode": portal.theme_mode,
        },
        "role": role,
        "cards": [c.as_dict() for c in cards],
        "quick_actions": [a.as_dict() for a in actions],
        "banners": [b.as_dict() for b in banners],
        "navigation_items": [n.as_dict() for n in navs],
        "metrics": {
            "visit_count": int(visit_count or 0),
            "click_count": int(click_count or 0),
            "read_count": int(read_count or 0),
        },
    }


def upsert_portal(db: Session, payload, operator: User) -> Portal:
    portal = get_active_portal(db)
    portal.brand_name = payload.brand_name
    portal.slogan = payload.slogan
    portal.intro = payload.intro
    portal.hero_tagline = payload.hero_tagline
    portal.primary_color = payload.primary_color
    portal.accent_color = payload.accent_color
    portal.layout_mode = payload.layout_mode
    portal.theme_mode = payload.theme_mode
    portal.updated_by = operator.id
    portal.status = "draft"
    portal.review_status = "pending"
    return portal


def _content_model(entity_type: str):
    mapping = {
        "card": PortalCard,
        "quick_action": QuickAction,
        "banner": Banner,
        "navigation": NavigationItem,
    }
    if entity_type not in mapping:
        raise AppError("内容类型不正确")
    return mapping[entity_type]


def list_entities(db: Session, entity_type: str, portal_id: int) -> list:
    model = _content_model(entity_type)
    return db.scalars(select(model).where(model.portal_id == portal_id).order_by(model.sort_order.asc(), model.id.asc())).all()


def create_entity(db: Session, entity_type: str, portal_id: int, payload, operator: User):
    model = _content_model(entity_type)
    item = model(
        portal_id=portal_id,
        content_key=f"{_content_prefix(entity_type)}_{datetime.now().timestamp()}",
        version=1,
        status="draft",
        review_status="pending",
        created_by=operator.id,
        updated_by=operator.id,
        **payload.model_dump(exclude_unset=True),
    )
    db.add(item)
    return item


def update_entity(db: Session, entity_type: str, item_id: int, payload, operator: User):
    model = _content_model(entity_type)
    item = db.get(model, item_id)
    if not item:
        raise AppError("未找到对应内容", 404, 404)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    item.version += 1
    item.status = "draft"
    item.review_status = "pending"
    item.updated_by = operator.id
    return item


def delete_entity(db: Session, entity_type: str, item_id: int) -> None:
    model = _content_model(entity_type)
    item = db.get(model, item_id)
    if not item:
        raise AppError("未找到对应内容", 404, 404)
    db.delete(item)


def publish_portal(db: Session, operator: User, title: str, summary: str | None = None) -> PublishHistory:
    portal = get_active_portal(db)
    cards = list_entities(db, "card", portal.id)
    actions = list_entities(db, "quick_action", portal.id)
    banners = list_entities(db, "banner", portal.id)
    navs = list_entities(db, "navigation", portal.id)
    for item in [portal, *cards, *actions, *banners, *navs]:
        item.status = "published"
        item.review_status = "approved"
        item.published_by = operator.id
        item.published_at = datetime.now(timezone.utc)
    latest = db.scalar(select(func.coalesce(func.max(PublishHistory.version), 0)).where(PublishHistory.portal_id == portal.id))
    snapshot = {
        "portal": {
            "id": portal.id,
            "brand_name": portal.brand_name,
            "slogan": portal.slogan,
            "intro": portal.intro,
            "hero_tagline": portal.hero_tagline,
            "primary_color": portal.primary_color,
            "accent_color": portal.accent_color,
            "layout_mode": portal.layout_mode,
            "theme_mode": portal.theme_mode,
        },
        "cards": [c.as_dict() for c in cards],
        "quick_actions": [a.as_dict() for a in actions],
        "banners": [b.as_dict() for b in banners],
        "navigation_items": [n.as_dict() for n in navs],
    }
    history = PublishHistory(
        portal_id=portal.id,
        version=int(latest or 0) + 1,
        title=title,
        summary=summary,
        snapshot_json=json.dumps(snapshot, ensure_ascii=False),
        published_by=operator.id,
        published_by_name=operator.display_name,
        published_at=datetime.now(timezone.utc),
    )
    db.add(history)
    return history


def rollback_publish(db: Session, history_id: int, operator: User, reason: str | None = None) -> RollbackLog:
    history = db.get(PublishHistory, history_id)
    if not history:
        raise AppError("未找到发布历史", 404, 404)
    snapshot = json.loads(history.snapshot_json)
    portal = get_active_portal(db)
    portal_data = snapshot["portal"]
    for key, value in portal_data.items():
        if key in {"id"}:
            continue
        setattr(portal, key, value)
    collections = {
        "cards": PortalCard,
        "quick_actions": QuickAction,
        "banners": Banner,
        "navigation_items": NavigationItem,
    }
    for key, model in collections.items():
        db.query(model).filter(model.portal_id == portal.id).delete()
        for raw in snapshot.get(key, []):
            raw.pop("id", None)
            raw.pop("created_at", None)
            raw.pop("updated_at", None)
            raw.pop("published_at", None)
            raw["portal_id"] = portal.id
            item = model(**raw)
            item.status = "published"
            item.review_status = "approved"
            item.published_by = operator.id
            item.published_at = datetime.now(timezone.utc)
            db.add(item)
    log = RollbackLog(
        portal_id=portal.id,
        history_id=history.id,
        entity_type="portal",
        entity_key="portal_home",
        from_version=history.version + 1,
        to_version=history.version,
        reason=reason,
        operator_id=operator.id,
        operator_name=operator.display_name,
    )
    db.add(log)
    return log
