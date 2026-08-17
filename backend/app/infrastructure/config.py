from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+asyncpg://insider:insider@postgres:5432/insider_watch"
    redis_url: str = "redis://redis:6379/0"
    sec_user_agent: str = "INSIDER-WATCH prototype research@example.com"
    cors_origins: str = "http://localhost:3000"
    sentry_dsn: str | None = None
    oidc_issuer: str | None = None
    oidc_audience: str = "insider-watch"
    
    intelligence_llm_provider: str | None = None
    gemini_api_key: str | None = None
    openai_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
