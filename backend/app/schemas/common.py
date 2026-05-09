from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field


class AppSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True, str_strip_whitespace=True)


class MessageResponse(AppSchema):
    code: int = 200
    message: str = "操作成功"
    data: Any = None


class PagingQuery(AppSchema):
    page: int = Field(1, ge=1)
    page_size: int = Field(10, ge=1, le=100)
    keyword: str | None = Field(default=None, max_length=100)


class PageResult(AppSchema):
    total: int
    items: list[Any]
