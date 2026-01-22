"""Application configuration using Pydantic Settings."""

from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI (optional - for future LLM-based parsing)
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"

    # Notion
    notion_api_key: str
    notion_database_id: str

    # Auth
    auth_token: str

    # Feature flags
    use_llm_parser: bool = False  # Set to True to enable LLM-based parsing


def get_settings() -> Settings:
    """Get application settings (cached)."""
    return Settings()
