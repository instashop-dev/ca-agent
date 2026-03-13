from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/tax_notice_agent")
    url_sync: str = Field(default="postgresql+psycopg2://postgres:postgres@localhost:5432/tax_notice_agent")


class RedisSettings(BaseSettings):
    url: str = Field(default="redis://localhost:6379/0")


class AppSettings(BaseSettings):
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    title: str = Field(default="Tax Notice Agent API")
    description: str = Field(default="AI-powered assistant for Chartered Accountants")
    version: str = Field(default="0.1.0")


class StorageSettings(BaseSettings):
    upload_dir: str = Field(default="./uploads")


class LLMSettings(BaseSettings):
    provider: str = Field(default="openai")
    model: str = Field(default="gpt-4o-mini")
    temperature: float = Field(default=0.1)
    max_tokens: int = Field(default=2000)
    api_key: str = Field(default="")


class KanoonSettings(BaseSettings):
    api_key: str = Field(default="")
    base_url: str = Field(default="https://api.indiankanoon.com")


class LoggingSettings(BaseSettings):
    level: str = Field(default="INFO")
    format: str = Field(default="json")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        case_sensitive=False,
    )

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    app: AppSettings = Field(default_factory=AppSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    kanoon: KanoonSettings = Field(default_factory=KanoonSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


settings = Settings()