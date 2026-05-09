from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )


class WorkflowMixin:
    content_key: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    review_status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_by: Mapped[int | None] = mapped_column(Integer, nullable=True)


class NamedContentMixin:
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(180), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str | None] = mapped_column(String(240), nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(String(80), nullable=True)
    badge: Mapped[str | None] = mapped_column(String(50), nullable=True)
    color: Mapped[str | None] = mapped_column(String(32), nullable=True)
    action_text: Mapped[str | None] = mapped_column(String(60), nullable=True)
    action_url: Mapped[str | None] = mapped_column(String(240), nullable=True)
    route: Mapped[str | None] = mapped_column(String(240), nullable=True)
    link_url: Mapped[str | None] = mapped_column(String(240), nullable=True)
    cover_url: Mapped[str | None] = mapped_column(String(240), nullable=True)
    open_mode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    parent_key: Mapped[str | None] = mapped_column(String(64), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": getattr(self, "id", None),
            "content_key": self.content_key,
            "version": self.version,
            "status": self.status,
            "review_status": self.review_status,
            "title": self.title,
            "subtitle": self.subtitle,
            "description": self.description,
            "summary": self.summary,
            "content": self.content,
            "icon": self.icon,
            "badge": self.badge,
            "color": self.color,
            "action_text": self.action_text,
            "action_url": self.action_url,
            "route": self.route,
            "link_url": self.link_url,
            "cover_url": self.cover_url,
            "open_mode": self.open_mode,
            "parent_key": self.parent_key,
            "sort_order": self.sort_order,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "published_by": self.published_by,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
