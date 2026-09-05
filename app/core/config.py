from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "flyrank-capstone-image-relevance"
    app_env: str = "development"
    debug: bool = False

    database_url: str = ""
    redis_url: str = ""
    celery_broker_url: str = ""
    celery_result_backend: str = ""

    ai_provider: str = "gemini"
    ai_api_key: str = ""
    ai_model: str = ""
    embedding_model: str = ""

    ai_max_calls_per_job: int = 100
    ai_max_estimated_cost: float = 0.0

    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

