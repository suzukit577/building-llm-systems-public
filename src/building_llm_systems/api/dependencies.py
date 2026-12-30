"""Resolve application dependencies from a FastAPI request"""

from typing import Annotated, cast

from fastapi import Depends, Request

from building_llm_systems.config import Settings


def get_settings(request: Request) -> Settings:
    """Return the settings bound when the application was created"""

    # Use application state so each test can supply its own settings
    return cast(Settings, request.app.state.settings)


SettingsDependency = Annotated[Settings, Depends(get_settings)]
