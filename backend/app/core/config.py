"""Application configuration loaded and validated from environment variables or DPAPI store."""

import secrets
from functools import lru_cache
from pathlib import Path
from typing import List, Optional
from urllib.parse import quote_plus

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.secrets_store import load_dpapi_secrets


BASE_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BASE_DIR.parent


class Settings(BaseSettings):
    """Typed application settings validated at startup."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SkillMatch AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"

    SECRET_KEY: str = Field(default="")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "resume_job_matcher"
    DATABASE_URL: Optional[str] = None

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 5

    ML_MODELS_DIR: str = "../ml_project/models"
    ML_OUTPUTS_DIR: str = "../ml_project/outputs"
    SENTENCE_BERT_MODEL: str = "all-MiniLM-L6-v2"

    @model_validator(mode="after")
    def populate_from_dpapi_or_ephemeral(self) -> "Settings":
        dpapi = load_dpapi_secrets()
        if not self.DB_PASSWORD and dpapi.get("DB_PASSWORD"):
            self.DB_PASSWORD = dpapi["DB_PASSWORD"]
        if not self.SECRET_KEY or self.SECRET_KEY.startswith("replace-with-"):
            self.SECRET_KEY = dpapi.get("SECRET_KEY") or secrets.token_hex(32)
        return self

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if value and len(value.strip()) < 16:
            raise ValueError("SECRET_KEY must be at least 16 characters long.")
        return value

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def upload_path(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def ml_models_path(self) -> Path:
        path = Path(self.ML_MODELS_DIR)
        if not path.is_absolute():
            path = (BASE_DIR / path).resolve()
        return path

    @property
    def ml_outputs_path(self) -> Path:
        path = Path(self.ML_OUTPUTS_DIR)
        if not path.is_absolute():
            path = (BASE_DIR / path).resolve()
        return path

    @property
    def sqlalchemy_database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        user = quote_plus(self.DB_USER)
        password = quote_plus(self.DB_PASSWORD)
        auth = f"{user}:{password}" if self.DB_PASSWORD else user
        return f"mysql+pymysql://{auth}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache()
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
