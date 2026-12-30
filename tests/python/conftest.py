"""Provide a FastAPI client with a temporary database"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from building_llm_systems.config import Settings
from building_llm_systems.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """An HTTP client with fresh state for each test"""

    # Use a separate database per fixture to isolate model history
    settings = Settings(
        database_path=tmp_path / "app.db",
        static_directory=tmp_path / "dist",
        openai_api_key=None,
    )
    with TestClient(create_app(settings), base_url="http://127.0.0.1") as test_client:
        yield test_client
