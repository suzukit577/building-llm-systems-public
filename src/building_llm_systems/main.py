"""FastAPI application factory and Python runtime entry point"""

from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from building_llm_systems.api import expenses, experiments, labs, runs, runtime
from building_llm_systems.config import Settings
from building_llm_systems.content.catalog import chapters, experiment_prompts
from building_llm_systems.infrastructure.database import initialize_database
from building_llm_systems.static import SpaStaticFiles

APPLICATION_CSP = (
    "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; "
    "img-src 'self' data:; script-src 'self'; style-src 'self'; connect-src 'self'"
)
API_DOCS_CSP = (
    "default-src 'self'; base-uri 'self'; frame-ancestors 'none'; "
    "img-src 'self' data: https://fastapi.tiangolo.com; "
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; connect-src 'self'"
)
LOCAL_ORIGINS = {
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
    "http://localhost:3000",
    "http://localhost:8000",
}


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build an application with optional explicit settings"""

    runtime_settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # Check content and schema on startup before serving any chapter
        chapters()
        experiment_prompts()
        initialize_database(runtime_settings.database_path)
        yield

    application = FastAPI(
        title="Building LLM Systems API",
        version="0.2.0",
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/v1/openapi.json",
        strict_content_type=True,
        lifespan=lifespan,
    )
    application.state.settings = runtime_settings
    # Restrict Host to protect the unauthenticated local API against DNS rebinding
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["127.0.0.1", "localhost"],
    )
    application.add_middleware(BaseHTTPMiddleware, dispatch=_enforce_local_origin)
    # Register this middleware last so even rejected requests receive the headers
    application.add_middleware(BaseHTTPMiddleware, dispatch=_add_security_headers)
    application.include_router(runtime.router)
    application.include_router(expenses.router)
    application.include_router(experiments.router)
    application.include_router(labs.router)
    application.include_router(runs.router)

    index_file = runtime_settings.static_directory / "index.html"
    if index_file.is_file():
        application.mount("/", SpaStaticFiles(directory=runtime_settings.static_directory, html=True), name="spa")
    return application


async def _enforce_local_origin(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Limit browser state changes to local origins"""

    origin = request.headers.get("origin")
    if request.method not in {"GET", "HEAD", "OPTIONS"} and origin is not None and origin not in LOCAL_ORIGINS:
        # Allow clients such as curl without an Origin header and reject foreign browser origins
        return JSONResponse(status_code=403, content={"detail": "Origin is not allowed."})
    return await call_next(request)


async def _add_security_headers(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    response = await call_next(request)
    # Keep the local browser boundary explicit in case the host changes later
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    # Only Swagger UI needs FastAPI's default CDN assets and inline initialization script
    response.headers["Content-Security-Policy"] = API_DOCS_CSP if request.url.path == "/api/docs" else APPLICATION_CSP
    return response


app = create_app()
