from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base import NamedContentMixin, TimestampMixin, WorkflowMixin


class PortalCard(Base, TimestampMixin, WorkflowMixin, NamedContentMixin):
    __tablename__ = "portal_cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)


class QuickAction(Base, TimestampMixin, WorkflowMixin, NamedContentMixin):
    __tablename__ = "quick_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)


class Banner(Base, TimestampMixin, WorkflowMixin, NamedContentMixin):
    __tablename__ = "banners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)
    exposure_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    read_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    start_at: Mapped[str | None] = mapped_column(String(32), nullable=True)
    end_at: Mapped[str | None] = mapped_column(String(32), nullable=True)


class NavigationItem(Base, TimestampMixin, WorkflowMixin, NamedContentMixin):
    __tablename__ = "navigation_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    portal_id: Mapped[int] = mapped_column(ForeignKey("portals.id"), nullable=False, index=True)
