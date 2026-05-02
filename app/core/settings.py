from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DB_")
    ASYNC_DSN: str = "AsyncDSN"
    SYNC_DSN: str = "postgresql+psycopg2://postgres:password@localhost:5434/postgres"
    ECHO: bool = False
    POOL_SIZE: int = 5
    POOL_OVERFLOW: int = 10
    POOL_RECYCLE: int = 1800


class PineconeSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PINECONE_")
    API_KEY: str = "API Key"
    INDEX_NAME: str = "pdf-summary"
    DIMENTIONS: int = 1536
    HOST: str = "http://localhost:5080"
    NAMESPACE: str = "pdf_summary_api"


class Settings(BaseSettings):
    ENVIRONMENT: Literal["local", "dev", "staging", "production"] = "dev"

    SERVICE_NAME: str = "PDF Summary API"
    SERVICE_HOST: str = "0.0.0.0"
    SERVICE_PORT: int = 8000
    NUMBER_OF_WORKERS: int = 1
    RELOAD: bool = True

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_API_KEY: str = ""

    MAX_UPLOAD_MB: int = 50
    MAX_PAGES: int = 100
    CHUNK_CHAR_SIZE: int = 4000
    CHUNK_OVERLAP: int = 100
    MIN_IMAGE_BYTES: int = 8000

    INTERNAL_API_URL: str = "http://127.0.0.1:8000/api"
    UPLOAD_TIMEOUT_S: float = 600.0

    db: DBSettings = DBSettings()
    pinecone: PineconeSettings = PineconeSettings()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()
