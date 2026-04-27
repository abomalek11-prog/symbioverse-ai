from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    local_only_mode: bool = Field(default=True, alias="LOCAL_ONLY_MODE")
    redact_logs: bool = Field(default=True, alias="REDACT_LOGS")

    database_path: str = Field(default="./data/symbioverse.db", alias="DATABASE_PATH")
    memory_encryption_key: str = Field(default="", alias="MEMORY_ENCRYPTION_KEY")

    model_provider: str = Field(default="ollama", alias="MODEL_PROVIDER")
    model_name: str = Field(default="qwen2.5:7b-instruct", alias="MODEL_NAME")
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")

    whisper_model_size: str = Field(default="small", alias="WHISPER_MODEL_SIZE")
    whisper_compute_type: str = Field(default="int8", alias="WHISPER_COMPUTE_TYPE")
    whisper_device: str = Field(default="cpu", alias="WHISPER_DEVICE")

    @property
    def database_file(self) -> Path:
        return Path(self.database_path).expanduser().resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
