from __future__ import annotations

from app.schemas.common import AppSchema


class PublishHistoryItem(AppSchema):
    id: int
    version: int
    title: str
    summary: str | None = None
    published_by_name: str | None = None
    published_at: str
    snapshot_json: str


class AccessStatItem(AppSchema):
    stat_date: str
    event_type: str
    target_type: str
    target_key: str | None = None
    target_title: str | None = None
    count: int


class RollbackLogItem(AppSchema):
    id: int
    entity_type: str
    entity_key: str
    from_version: int
    to_version: int
    reason: str | None = None
    operator_name: str | None = None
    created_at: str
