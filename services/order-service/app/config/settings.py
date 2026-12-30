import os
from pathlib import Path

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


SERVICE_ROOT = Path(__file__).resolve().parents[2]

APP_ENV = os.getenv("APP_ENV", "local")

ENV_FILES = {
    "local": SERVICE_ROOT / ".env",
    "test": SERVICE_ROOT / ".env.test",
}

if APP_ENV not in ENV_FILES:
    raise ValueError(f"Unsupported APP_ENV: {APP_ENV}")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILES[APP_ENV],
        env_file_encoding="utf-8",
    )

    product_service_base_url: AnyHttpUrl
    inventory_service_base_url: AnyHttpUrl

    database_host: str
    database_port: int = Field(ge=1, le=65535)
    database_name: str
    database_user: str
    database_password: SecretStr

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls,
        init_settings,
        env_settings,
        dotenv_settings,
        file_secret_settings,
    ):
        return (dotenv_settings,)


settings = Settings()