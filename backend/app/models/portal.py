from __future__ import annotations

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base import TimestampMixin, WorkflowMixin


class Portal(Base, TimestampMixin, WorkflowMixin):
    __tablename__ = "portals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    brand_name: Mapped[str] = mapped_column(String(120), nullable=False)
    slogan: Mapped[str] = mapped_column(String(160), nullable=False)
    intro: Mapped[str] = mapped_column(Text, nullable=False)
    hero_tagline: Mapped[str | None] = mapped_column(String(160), nullable=True)
    primary_color: Mapped[str | None] = mapped_column(String(32), nullable=True)
    accent_color: Mapped[str | None] = mapped_column(String(32), nullable=True)
    layout_mode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    theme_mode: Mapped[str | None] = mapped_column(String(32), nullable=True)
