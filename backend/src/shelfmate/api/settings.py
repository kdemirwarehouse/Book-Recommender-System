"""Settings read from ``SHELFMATE_*`` environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SHELFMATE_")

    artifact_dir: Path = Path("artifacts")
    cors_origins: list[str] = []
