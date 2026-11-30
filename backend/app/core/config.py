from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/postgres"
    jwt_secret: str = "dev-only-secret-change-me"
    jwt_expire_minutes: int = 1440
    xendit_secret_key: str = ""
    xendit_callback_token: str = ""
    xendit_api_url: str = "https://api.xendit.co"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    google_client_id: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
