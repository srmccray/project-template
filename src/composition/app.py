"""FastAPI composition root (ADR-0013, ADR-0015)."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter, Depends, FastAPI, Response
from identity_client import JWTVerifier, KeyRingSource, Principal
from pydantic import BaseModel

from composition.auth import build_verifier, mount_auth
from composition.runtime_config import get_settings
from core.database import Database
from core.problems import register_problem_handlers
from core.settings import Settings


class Health(BaseModel):
    """Readiness and liveness payload for ``GET /healthz``."""

    status: str
    version: str
    environment: str
    auth_mode: str
    database: str
    db: str | None = None


class SessionInfo(BaseModel):
    """Authenticated principal summary for ``GET /api/v1/session-info``."""

    sub: str
    email: str | None = None
    auth_mode: str
    roles: list[str]
    ws_id: str | None = None
    perms: list[str]


def create_app(
    settings: Settings | None = None,
    *,
    database: Database | None = None,
    verifier: JWTVerifier | None = None,
    identity_transport: httpx.AsyncBaseTransport | None = None,
    site_keys: KeyRingSource | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> FastAPI:
    """Create the FastAPI application."""
    cfg = settings or get_settings()
    db = database or Database(cfg.database_url)
    jwt = verifier or build_verifier(cfg, identity_transport)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await db.dispose()

    app = FastAPI(title="project-template", version=cfg.app_version, lifespan=lifespan)
    register_problem_handlers(app)

    auth_router, require_user = mount_auth(
        cfg,
        jwt,
        site_keys=site_keys,
        transport=identity_transport,
        clock=clock,
    )
    app.include_router(auth_router)

    @app.get("/healthz", response_model=Health, response_model_exclude_none=True, tags=["ops"])
    async def healthz(response: Response, check_db: bool = False) -> Health:
        """Liveness probe; ``check_db=true`` executes ``SELECT 1``."""
        db_state: str | None = None
        if check_db:
            db_state = "ok" if await db.ping() else "error"
            if db_state == "error":
                response.status_code = 503
        return Health(
            status="degraded" if db_state == "error" else "ok",
            version=cfg.app_version,
            environment=cfg.environment,
            auth_mode=cfg.auth_mode,
            database=cfg.database,
            db=db_state,
        )

    api = APIRouter(prefix="/api/v1", dependencies=[Depends(require_user)])

    @api.get("/session-info", response_model=SessionInfo, tags=["session"])
    async def session_info(principal: Principal = Depends(require_user)) -> SessionInfo:
        """Return the verified caller's principal claims and active service auth mode."""
        return SessionInfo(
            sub=principal.sub,
            email=principal.email,
            auth_mode=cfg.auth_mode,
            roles=principal.roles,
            ws_id=principal.ws_id,
            perms=principal.perms,
        )

    app.include_router(api)
    return app


app = create_app()
