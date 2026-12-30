"""Test runtime settings resolution"""

from pathlib import Path

import pytest

from building_llm_systems.config import Settings


def test_settings_reads_api_key_from_explicit_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Read the API key from the specified dotenv file when the environment omits it"""

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=file-value\n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() == "file-value"


def test_os_environment_takes_precedence_over_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Prefer the process environment when it conflicts with dotenv"""

    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=file-value\n", encoding="utf-8")
    monkeypatch.setenv("OPENAI_API_KEY", "environment-value")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() == "environment-value"


def test_blank_api_key_keeps_provider_disabled(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Treat the example's empty value as an unavailable provider"""

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=   \n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert settings.resolved_api_key() is None
