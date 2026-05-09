from __future__ import annotations

from pydantic import Field, field_validator

from app.schemas.common import AppSchema


class PortalUpsertRequest(AppSchema):
    brand_name: str = Field(min_length=2, max_length=120)
    slogan: str = Field(min_length=2, max_length=160)
    intro: str = Field(min_length=10, max_length=1000)
    hero_tagline: str | None = Field(default=None, max_length=160)
    primary_color: str | None = Field(default=None, max_length=32)
    accent_color: str | None = Field(default=None, max_length=32)
    layout_mode: str | None = Field(default="split", max_length=32)
    theme_mode: str | None = Field(default="light", max_length=32)


class ContentUpsertRequest(AppSchema):
    title: str = Field(min_length=1, max_length=120)
    subtitle: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=1000)
    summary: str | None = Field(default=None, max_length=240)
    content: str | None = Field(default=None, max_length=2000)
    icon: str | None = Field(default=None, max_length=80)
    badge: str | None = Field(default=None, max_length=50)
    color: str | None = Field(default=None, max_length=32)
    action_text: str | None = Field(default=None, max_length=60)
    action_url: str | None = Field(default=None, max_length=240)
    route: str | None = Field(default=None, max_length=240)
    link_url: str | None = Field(default=None, max_length=240)
    cover_url: str | None = Field(default=None, max_length=240)
    open_mode: str | None = Field(default=None, max_length=32)
    parent_key: str | None = Field(default=None, max_length=64)
    sort_order: int = Field(default=0, ge=0, le=9999)

    @field_validator("action_url", "route", "link_url", "cover_url", mode="before")
    @classmethod
    def empty_to_none(cls, value: str | None) -> str | None:
        if value == "":
            return None
        return value
