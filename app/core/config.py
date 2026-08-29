"""Central, typed configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Runtime settings for the API, RAG pipeline, and LLM provider.

    Values in a local ``.env`` file override the defaults. The file is ignored by
    Git; use ``.env.example`` as the safe template.
    """

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Support Agent"
    environment: str = "development"
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    enable_llm: bool = False

    documents_path: Path = PROJECT_ROOT / "data" / "documents"
    vector_db_path: Path = PROJECT_ROOT / "data" / "vector_db"
    mock_data_path: Path = PROJECT_ROOT / "data" / "mock"
    rag_collection_name: str = "support_knowledge_base"
    chunk_size: int = Field(default=900, ge=200, le=4_000)
    chunk_overlap: int = Field(default=150, ge=0, le=1_000)
    retrieval_count: int = Field(default=4, ge=1, le=10)
    retrieval_min_score: float = Field(default=0.35, ge=0, le=1)


@lru_cache
def get_settings() -> Settings:
    """Return one shared settings object per process."""

    return Settings()
