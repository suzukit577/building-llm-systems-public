"""Runtime設定の読込境界を検証する"""

from pathlib import Path

import pytest

from building_llm_systems.config import Settings


def test_settings_reads_api_key_from_explicit_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """OS環境変数がない場合は指定したdotenv fileからAPI keyを読む"""

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=file-value\n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() == "file-value"


def test_os_environment_takes_precedence_over_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """OS環境変数とdotenv fileが競合した場合はOS環境変数を優先する"""

    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=file-value\n", encoding="utf-8")
    monkeypatch.setenv("OPENAI_API_KEY", "environment-value")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() == "environment-value"


def test_blank_api_key_keeps_provider_disabled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Exampleどおりの空値をprovider利用可能として扱わない"""

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=   \n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() is None
