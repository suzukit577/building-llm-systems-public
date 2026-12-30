"""Resolve runtime configuration and secrets in one place"""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Server settings loaded from the environment"""

    # Allow field names so tests and embedded callers can override environment values
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        extra="ignore",
        populate_by_name=True,
    )

    database_path: Path = Field(default=Path("data/app.db"), validation_alias="APP_DATABASE_PATH")
    static_directory: Path = Field(default=Path("dist"), validation_alias="APP_STATIC_DIRECTORY")
    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")

    def resolved_api_key(self) -> str | None:
        """Resolve a nonempty API key from dotenv or the process environment"""

        if not self.openai_api_key:
            return None
        # Treat blank and whitespace-only example values as missing keys
        value = self.openai_api_key.get_secret_value().strip()
        return value or None
