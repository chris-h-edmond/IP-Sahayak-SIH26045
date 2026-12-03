from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = "IP-SAKTI Sahayak"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://ipsakti@localhost:5432/ipsakti"
    llm_provider: str = "groq"
    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"
    embedding_model: str = "intfloat/multilingual-e5-base"
    embedding_dimension: int = 768
    retrieval_semantic_candidates: int = 10
    retrieval_keyword_candidates: int = 10
    retrieval_final_context: int = 6
    retrieval_min_similarity: float = 0.25
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    data_dir: Path = ROOT_DIR / "data"
    model_cache_dir: Path = ROOT_DIR / ".cache" / "models"
    tesseract_tessdata_dir: Path = ROOT_DIR / ".cache" / "tesseract" / "tessdata"

    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
