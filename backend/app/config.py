"""Runtime configuration loaded from environment / .env."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://rag:rag@localhost:5432/rag"

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-4-5"

    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536

    top_k: int = 5
    # Cosine similarity floor for the top-1 retrieved chunk. Below this we
    # short-circuit to the canonical refusal response without calling the LLM.
    min_score: float = 0.25


settings = Settings()
