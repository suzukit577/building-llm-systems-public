"""Serve the React application from FastAPI"""

from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

from starlette.exceptions import HTTPException
from starlette.responses import FileResponse, Response
from starlette.staticfiles import StaticFiles


class SpaStaticFiles(StaticFiles):
    """Serve the React entry point for non-asset GET routes"""

    async def get_response(self, path: str, scope: MutableMapping[str, Any]) -> Response:
        try:
            return await super().get_response(path, scope)
        except HTTPException as error:
            # Limit the fallback to browser routes so missing assets still return errors
            if error.status_code != 404 or Path(path).suffix:
                raise
            if self.directory is None:
                raise RuntimeError("Static directory is not configured") from error
            return FileResponse(Path(self.directory) / "index.html")
