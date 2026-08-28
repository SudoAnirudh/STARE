import os
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = Field(default="mock", alias="LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4o-mini", alias="LLM_MODEL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_base_url: str = Field(default="", alias="LLM_BASE_URL")
    temperature: float = Field(default=0.0, alias="TEMPERATURE")
    top_k: int = Field(default=5, alias="TOP_K")
    data_dir: Path = Field(default=BASE_DIR / "data", alias="DATA_DIR")
    kb_dir: Path = Field(default=BASE_DIR / "knowledge-base", alias="KB_DIR")
    seed: int = Field(default=42, alias="SEED")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    @property
    def is_llm_configured(self) -> bool:
        return bool(self.llm_api_key.strip()) and self.llm_provider.lower() != "mock"


settings = Settings()
