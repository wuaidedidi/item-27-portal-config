from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "企业主页与内部门户配置平台"
    env: str = "production"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 720
    database_url: str = "sqlite:///./data/app.db"
    frontend_origin: str = "http://localhost:3000"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
