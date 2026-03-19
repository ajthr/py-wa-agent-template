"""Global configuration from environment variables and config files."""

import logging
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """WhatsApp Bot configuration.

    All values are read from environment variables (or a .env file).
    """

    # --- Meta / WhatsApp Cloud API ---
    whatsapp_api_token: str
    whatsapp_phone_number_id: str
    whatsapp_business_account_id: str = ""
    webhook_verify_token: str
    meta_api_version: str = "v21.0"

    # --- Database ---
    database_url: str = "sqlite+aiosqlite:///./data/bot.db"

    # --- Media Storage ---
    storage_backend: str = "local"  # "local" | "s3"
    media_dir: str = "./data/media"

    # S3 / MinIO
    s3_endpoint: str = ""
    s3_bucket: str = "wa-media"
    s3_access_key: str = ""
    s3_secret_key: str = ""
    s3_region: str = "us-east-1"

    # --- Vector DB ---
    qdrant_url: str = "http://localhost:6333"

    # ### Server ###
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_env: str = "dev"

    # ### LLM ###
    gemini_api_key: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


def _load_app_metadata() -> dict[str, Any]:
    """Load core application metadata from config/app.yaml.

    Returns an empty dict if the file is missing so the app doesn't crash
    if mounted without it in certain environments.
    """
    config_path = Path("config/app.yaml")
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data.get("app", {})
        except Exception as e:
            logging.getLogger(__name__).warning("Failed to parse app.yaml: %s", e)
    return {}


def _load_llm_metadata() -> dict[str, Any]:
    """Load LLM configuration and prompts from config/llm.yaml."""
    config_path = Path("config/llm.yaml")
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data.get("llm", {})
        except Exception as e:
            logging.getLogger(__name__).warning("Failed to parse llm.yaml: %s", e)
    return {}


settings = Settings()
APP_METADATA = _load_app_metadata()
LLM_METADATA = _load_llm_metadata()

