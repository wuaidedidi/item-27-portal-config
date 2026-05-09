from __future__ import annotations

from pydantic import EmailStr, Field, field_validator

from app.schemas.common import AppSchema


class UserListItem(AppSchema):
    id: int
    username: str
    display_name: str
    role: str
    status: str
    email: str | None = None
    phone: str | None = None
    department: str | None = None
    created_at: str


class UserAdminUpdateRequest(AppSchema):
    display_name: str = Field(min_length=2, max_length=40)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    department: str | None = Field(default=None, max_length=80)
    role: str = Field(min_length=3, max_length=32)
    status: str = Field(min_length=3, max_length=32)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value in (None, ""):
            return None
        if not __import__("re").fullmatch(r"1\d{10}", value):
            raise ValueError("手机号格式不正确")
        return value
