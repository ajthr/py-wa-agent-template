"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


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

    # --- Server ---
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()
