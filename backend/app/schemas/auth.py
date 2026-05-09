from __future__ import annotations

from pydantic import EmailStr, Field, field_validator

from app.schemas.common import AppSchema


class RegisterRequest(AppSchema):
    username: str = Field(min_length=4, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=6, max_length=64)
    display_name: str = Field(min_length=2, max_length=40)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    department: str | None = Field(default=None, max_length=80)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value in (None, ""):
            return None
        if not __import__("re").fullmatch(r"1\d{10}", value):
            raise ValueError("手机号格式不正确")
        return value


class LoginRequest(AppSchema):
    username: str = Field(min_length=4, max_length=30)
    password: str = Field(min_length=6, max_length=64)


class LoginData(AppSchema):
    access_token: str
    token_type: str = "bearer"


class UserInfo(AppSchema):
    id: int
    username: str
    display_name: str
    role: str
    status: str
    email: str | None = None
    phone: str | None = None
    department: str | None = None
    avatar_url: str | None = None


class MeUpdateRequest(AppSchema):
    display_name: str = Field(min_length=2, max_length=40)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    department: str | None = Field(default=None, max_length=80)
    avatar_url: str | None = Field(default=None, max_length=255)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value in (None, ""):
            return None
        if not __import__("re").fullmatch(r"1\d{10}", value):
            raise ValueError("手机号格式不正确")
        return value


class PasswordUpdateRequest(AppSchema):
    old_password: str = Field(min_length=6, max_length=64)
    new_password: str = Field(min_length=6, max_length=64)
