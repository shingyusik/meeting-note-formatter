"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"

    # Notion
    notion_api_key: str
    notion_database_id: str

    # Auth
    auth_token: str


def get_settings() -> Settings:
    """Get application settings (cached)."""
    return Settings()
