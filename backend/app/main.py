"""App factory. Run: ``uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000``."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import __version__
from app.api import health
from app.config import Settings, get_settings
from app.db import migrate
from app.db.session import make_engine
from app.errors import install_error_handlers
from app.security import MutationGuardMiddleware


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        settings.ensure_dirs()
        migrate.upgrade(settings.database_url)  # bring the schema to head on every start
        app.state.engine = make_engine(settings.database_url)
        try:
            yield
        finally:
            app.state.engine.dispose()

    app = FastAPI(title="DS Archive", version=__version__, lifespan=lifespan)
    app.state.settings = settings
    install_error_handlers(app)

    # Starlette runs the last-added middleware first: host check -> CORS -> mutation guard.
    app.add_middleware(MutationGuardMiddleware, allowed_origins=settings.allowed_origins)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.allowed_origins),
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
        allow_credentials=False,
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(settings.allowed_hosts))

    app.include_router(health.router, prefix="/api")
    return app


app = create_app()
