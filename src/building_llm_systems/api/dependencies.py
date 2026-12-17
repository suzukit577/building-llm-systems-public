"""FastAPI requestからapplication dependencyを解決する"""

from typing import Annotated, cast

from fastapi import Depends, Request

from building_llm_systems.config import Settings


def get_settings(request: Request) -> Settings:
    """Application作成時に固定したsettingsを返す"""

    # Testごとに明示settingsを注入できるよう、global singletonではなくapp stateを使う
    return cast(Settings, request.app.state.settings)


SettingsDependency = Annotated[Settings, Depends(get_settings)]
