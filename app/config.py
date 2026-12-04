"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with safe defaults for local development."""

    app_name: str = "Docker Security Audit API"
    app_version: str = "1.0.0"
    app_env: str = "development"
    database_url: str = "sqlite:///./docker_audit.db"
    seed_sample_data: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
