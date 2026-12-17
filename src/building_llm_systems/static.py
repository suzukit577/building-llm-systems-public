"""React SPAをFastAPIから配信するstatic adapter"""

from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

from starlette.exceptions import HTTPException
from starlette.responses import FileResponse, Response
from starlette.staticfiles import StaticFiles


class SpaStaticFiles(StaticFiles):
    """Asset以外のGET routeをReact entrypointへfallbackする"""

    async def get_response(self, path: str, scope: MutableMapping[str, Any]) -> Response:
        try:
            return await super().get_response(path, scope)
        except HTTPException as error:
            # Browser routeだけをfallbackし、欠落assetをHTML 200で隠さない
            if error.status_code != 404 or Path(path).suffix:
                raise
            if self.directory is None:
                raise RuntimeError("Static directory is not configured") from error
            return FileResponse(Path(self.directory) / "index.html")
