from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, unquote

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


def _normalize_database_url(value: str) -> str:
    if value.startswith("sqlite"):
        return value

    scheme, separator, remainder = value.partition("://")
    if not separator:
        return value

    authority, path_separator, path = remainder.partition("/")
    credentials, at_separator, host = authority.rpartition("@")
    if not at_separator or ":" not in credentials:
        return value

    username, _, password = credentials.partition(":")
    encoded_username = quote(unquote(username), safe="")
    encoded_password = quote(unquote(password), safe="")

    rebuilt_authority = f"{encoded_username}:{encoded_password}@{host}"
    return f"{scheme}://{rebuilt_authority}{path_separator}{path}"


class Settings(BaseSettings):
    app_name: str = "Study Notes AI API"
    api_v1_prefix: str = "/api/v1"
    environment: str = "development"
    debug: bool = True

    database_url: str = Field(alias="DATABASE_URL")
    jwt_secret: str = Field(default="local-dev-secret", alias="JWT_SECRET")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    frontend_url: str = "http://localhost:3000"
    openrouter_api_key: str | None = Field(default=None, alias="OPENROUTER_API_KEY")
    openrouter_model: str = "openai/gpt-oss-120b:free"
    use_mock_pipeline: bool = Field(default=False, alias="USE_MOCK_PIPELINE")

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        return _normalize_database_url(value)

    model_config = SettingsConfigDict(
        env_file=(BACKEND_DIR / ".env", PROJECT_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
