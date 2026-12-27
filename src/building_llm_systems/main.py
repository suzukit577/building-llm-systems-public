"""FastAPI application factoryとPython runtime entrypoint"""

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
    """明示settingsを注入可能なapplicationを作る"""

    runtime_settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # 起動時にcontentとschemaを検証し、不完全な教材を配信する前に停止する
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
    # 認証のないlocal APIをDNS rebinding経由で操作されないようHostを限定する
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["127.0.0.1", "localhost"],
    )
    application.add_middleware(BaseHTTPMiddleware, dispatch=_enforce_local_origin)
    # 拒否応答にもheaderを付与するため、最後に追加してmiddlewareの最外層に置く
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
    """Browserからの状態変更をlocal originだけに限定する"""

    origin = request.headers.get("origin")
    if request.method not in {"GET", "HEAD", "OPTIONS"} and origin is not None and origin not in LOCAL_ORIGINS:
        # Curl等のOriginを持たないclientは許可し、browserが送る外部Originだけを拒否する
        return JSONResponse(status_code=403, content={"detail": "Origin is not allowed."})
    return await call_next(request)


async def _add_security_headers(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    response = await call_next(request)
    # Local実行でもbrowser boundaryを明示し、将来のhost変更で危険なdefaultを持ち越さない
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    # Swagger UIだけはFastAPI既定のCDN assetとinline初期化scriptを必要とする
    response.headers["Content-Security-Policy"] = API_DOCS_CSP if request.url.path == "/api/docs" else APPLICATION_CSP
    return response


app = create_app()
