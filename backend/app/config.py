"""Typed application settings, loaded from environment / .env file.

Everything PaperTrail needs to know at runtime lives here: where to store data,
how to reach Ollama, which models to use, and the retrieval/generation knobs.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Root folder for all runtime data (PDFs, database, vector store).
    papertrail_data_dir: str = "./data"

    # Ollama connection + model names.
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3:latest"
    embed_model: str = "nomic-embed-text:latest"

    # Retrieval / generation tuning.
    top_k: int = 6
    max_distance: float = 1.0
    chunk_words: int = 220
    chunk_overlap: int = 40
    llm_temperature: float = 0.0

    # CORS.
    frontend_origin: str = "http://localhost:5173"

    # ---- Derived paths -------------------------------------------------------
    @property
    def data_dir(self) -> Path:
        return Path(self.papertrail_data_dir).expanduser().resolve()

    @property
    def papers_dir(self) -> Path:
        return self.data_dir / "papers"

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "papertrail.db"

    def ensure_dirs(self) -> None:
        self.papers_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance and make sure its folders exist."""
    settings = Settings()
    settings.ensure_dirs()
    return settings
