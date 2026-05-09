from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.core.response import success
from app.db.session import get_db
from app.models.user import User
from app.schemas.content import ContentUpsertRequest, PortalUpsertRequest
from app.services.portal_service import (
    create_entity,
    delete_entity,
    get_active_portal,
    list_entities,
    portal_payload,
    publish_portal,
    rollback_publish,
    update_entity,
    upsert_portal,
)

router = APIRouter(prefix="/api/portal", tags=["门户配置"])


@router.get("/current")
def current(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    portal = get_active_portal(db)
    return success(portal_payload(db, portal, user.role))


@router.put("/current")
def update_current(payload: PortalUpsertRequest, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator"))):
    portal = upsert_portal(db, payload, user)
    db.commit()
    db.refresh(portal)
    return success(portal_payload(db, portal, user.role), "门户配置已保存")


@router.post("/publish")
def publish(payload: dict, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator", "content_editor"))):
    title = payload.get("title", "门户首页发布")
    summary = payload.get("summary")
    history = publish_portal(db, user, title=title, summary=summary)
    db.commit()
    db.refresh(history)
    return success({"history_id": history.id, "version": history.version}, "已发布")


@router.post("/rollback/{history_id}")
def rollback(history_id: int, payload: dict, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator"))):
    log = rollback_publish(db, history_id, user, payload.get("reason"))
    db.commit()
    db.refresh(log)
    return success({"rollback_id": log.id}, "已回滚")


@router.get("/{entity_type}")
def list_content(entity_type: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    portal = get_active_portal(db)
    items = list_entities(db, entity_type, portal.id)
    return success([item.as_dict() for item in items])


@router.post("/{entity_type}")
def create_content(entity_type: str, payload: ContentUpsertRequest, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator", "content_editor"))):
    portal = get_active_portal(db)
    item = create_entity(db, entity_type, portal.id, payload, user)
    db.commit()
    db.refresh(item)
    return success(item.as_dict(), "已创建")


@router.put("/{entity_type}/{item_id}")
def update_content(entity_type: str, item_id: int, payload: ContentUpsertRequest, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator", "content_editor"))):
    item = update_entity(db, entity_type, item_id, payload, user)
    db.commit()
    db.refresh(item)
    return success(item.as_dict(), "已保存")


@router.delete("/{entity_type}/{item_id}")
def delete_content(entity_type: str, item_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("system_admin", "portal_configurator"))):
    delete_entity(db, entity_type, item_id)
    db.commit()
    return success(None, "已删除")
