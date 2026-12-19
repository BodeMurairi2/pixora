from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PATH_TO_ENV = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """
    Settings cached
    """
    model_config = SettingsConfigDict(
        env_file=PATH_TO_ENV/".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # PostgreSQL
    POSTGRES_USER:str = "pixora_ai"
    POSTGRES_PASSWORD:SecretStr = Field(min_length=5)
    POSTGRES_DB:str = "pixora"
    POSTGRES_HOST:str = "localhost"
    POSTGRES_PORT:int = 5432

    # Redis
    REDIS_URL:str = "redis://localhost:6379/0"

    # App
    DOMAIN:str = "localhost"
    DOC_PATH:str

    # Cloudflare R2 (image storage, S3-compatible)
    R2_ACCOUNT_ID:str
    R2_ACCESS_KEY_ID:str
    R2_SECRET_ACCESS_KEY:SecretStr
    R2_BUCKET_NAME:str
    R2_PUBLIC_URL:str | None = None

    @property
    def R2_ENDPOINT_URL(self)->str:
        """S3-compatible endpoint of the R2 account, for boto3's endpoint_url"""
        return f"https://{self.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"

    @property
    def DATABASE_URL(self)->URL:
        """getting db url"""
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD.get_secret_value(),
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB
        )

@lru_cache
def get_settings() -> Settings:
    """App setting cached"""
    return Settings()
