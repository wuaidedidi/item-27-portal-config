from __future__ import annotations

from datetime import datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base import TimestampMixin, utc_now


class PublishHistory(Base, TimestampMixin):
    __tablename__ = "publish_histories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    summary: Mapped[str | None] = mapped_column(String(240), nullable=True)
    snapshot_json: Mapped[str] = mapped_column(Text, nullable=False)
    published_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    published_by_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class AccessStat(Base, TimestampMixin):
    __tablename__ = "access_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    stat_date: Mapped[str] = mapped_column(Date, nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    target_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    target_key: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    target_title: Mapped[str | None] = mapped_column(String(120), nullable=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


class RollbackLog(Base, TimestampMixin):
    __tablename__ = "rollback_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)
    history_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(40), nullable=False)
    entity_key: Mapped[str] = mapped_column(String(64), nullable=False)
    from_version: Mapped[int] = mapped_column(Integer, nullable=False)
    to_version: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(240), nullable=True)
    operator_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    operator_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
