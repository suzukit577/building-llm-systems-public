"""Runtime設定とsecret解決を一か所へ集約する"""

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environmentから読み込むserver設定"""

    # Testや組み込み利用で環境変数より明示値を優先できるよう、field名での初期化も許可する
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
        """dotenvまたはOS環境変数から空でないAPI keyを解決する"""

        if not self.openai_api_key:
            return None
        # Example fileの空値を「API利用可能」と誤判定しないよう、空白だけの値も未設定として扱う
        value = self.openai_api_key.get_secret_value().strip()
        return value or None
