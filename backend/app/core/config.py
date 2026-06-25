from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./data/app.db"
    storage_dir: str = "./data/storage"

    # Origins allowed to call the API from the desktop renderer (Vite dev server).
    cors_allow_origins: list[str] = [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ]

    ollama_base_url: str = "http://localhost:11434"
    ollama_jd_model: str = "qwen3:8b"
    ollama_fit_model: str = "deepseek-r1:8b"
    ollama_resume_model: str = "qwen3:8b"
    ollama_cover_letter_model: str = "qwen3:8b"
    ollama_embedding_model: str = "nomic-embed-text"
    ollama_timeout_seconds: float = 60.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
