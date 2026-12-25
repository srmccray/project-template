"""Pure identifier derivation and template rewrite helpers for scripts/init_project.py."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
STACK_RE = re.compile(r"^[A-Z][A-Za-z0-9]*$")
COOKIE_RE = re.compile(r"^[a-z][a-z0-9_]{0,11}$")
AUTH_CHOICES = ("owner-private", "public-with-owner", "multi-user")
DB_CHOICES = ("postgres", "none")

DB_DEPS = ('"aiosqlite==', '"alembic==', '"asyncpg==', '"sqlalchemy[asyncio]==')

APP_NO_DB = '''"""FastAPI composition root (stateless, database-free service)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter, Depends, FastAPI
from identity_client import JWTVerifier, KeyRingSource, Principal
from pydantic import BaseModel

from composition.auth import build_verifier, mount_auth
from composition.runtime_config import get_settings
from core.problems import register_problem_handlers
from core.settings import Settings


class Health(BaseModel):
    """Readiness and liveness payload for ``GET /healthz``."""

    status: str
    version: str
    environment: str
    auth_mode: str
    database: str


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
    verifier: JWTVerifier | None = None,
    identity_transport: httpx.AsyncBaseTransport | None = None,
    site_keys: KeyRingSource | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> FastAPI:
    """Create the FastAPI application."""
    cfg = settings or get_settings()
    jwt = verifier or build_verifier(cfg, identity_transport)

    app = FastAPI(title="__SLUG__", version=cfg.app_version)
    register_problem_handlers(app)

    auth_router, require_user = mount_auth(
        cfg,
        jwt,
        site_keys=site_keys,
        transport=identity_transport,
        clock=clock,
    )
    app.include_router(auth_router)

    @app.get("/healthz", response_model=Health, tags=["ops"])
    async def healthz() -> Health:
        """Liveness probe."""
        return Health(
            status="ok",
            version=cfg.app_version,
            environment=cfg.environment,
            auth_mode=cfg.auth_mode,
            database="none",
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
'''


@dataclass(frozen=True)
class InitSpec:
    """Normalized initialization parameters for a new downstream service."""

    slug: str
    title: str
    stack_name: str
    bucket_prefix: str
    cookie_prefix: str
    site_cookie: str
    github_owner: str
    domain: str
    hosted_zone_name: str
    auth_mode: str
    db_mode: str


def validate_slug(value: str) -> str:
    """Validate and return a kebab-case service slug (2..40 chars, not project-template)."""
    cleaned = value.strip()
    if not (2 <= len(cleaned) <= 40) or not SLUG_RE.fullmatch(cleaned):
        raise ValueError("name must be 2..40 lowercase kebab-case chars (e.g. habit-tracker)")
    if cleaned == "project-template":
        raise ValueError("name must not equal 'project-template'")
    return cleaned


def derive_stack_name(slug: str, override: str | None = None) -> str:
    """Derive or validate a PascalCase CloudFormation stack prefix ending in Stack."""
    if override:
        cleaned = override.strip()
        if not STACK_RE.fullmatch(cleaned):
            raise ValueError("stack-name must be PascalCase ASCII (e.g. HabitTrackerStack)")
        return cleaned
    pascal = "".join(part.capitalize() for part in slug.split("-"))
    return f"{pascal}Stack"


def derive_cookie_prefix(slug: str, override: str | None = None) -> str:
    """Derive or validate a short lowercase cookie prefix."""
    if override:
        cleaned = override.strip()
        if not COOKIE_RE.fullmatch(cleaned):
            raise ValueError("cookie-prefix must match ^[a-z][a-z0-9_]{0,11}$")
        return cleaned
    parts = slug.split("-")
    derived = "".join(p[0] for p in parts)[:8] if len(parts) > 1 else parts[0][:2]
    return derived if COOKIE_RE.fullmatch(derived) else "svc"


def derive_title(slug: str) -> str:
    """Human-readable display title from a kebab-case slug."""
    return " ".join(part.capitalize() for part in slug.split("-"))


def derive_hosted_zone(domain: str, override: str | None = None) -> str:
    """Derive apex hosted zone from a domain name when override is omitted."""
    if override:
        return override.strip().rstrip(".")
    cleaned = domain.strip().rstrip(".")
    if not cleaned:
        return ""
    labels = cleaned.split(".")
    return ".".join(labels[-2:]) if len(labels) >= 2 else cleaned


def build_spec(
    *,
    name: str,
    stack_name: str | None = None,
    cookie_prefix: str | None = None,
    domain: str | None = None,
    hosted_zone_name: str | None = None,
    github_owner: str = "srmccray",
    auth_mode: str = "owner-private",
    db_mode: str = "postgres",
) -> InitSpec:
    """Build and validate a complete InitSpec."""
    slug = validate_slug(name)
    if auth_mode not in AUTH_CHOICES:
        raise ValueError(f"auth must be one of {AUTH_CHOICES}")
    if db_mode not in DB_CHOICES:
        raise ValueError(f"db must be one of {DB_CHOICES}")
    owner = github_owner.strip()
    if not owner:
        raise ValueError("github-owner must not be empty")
    stack = derive_stack_name(slug, stack_name)
    cookie = derive_cookie_prefix(slug, cookie_prefix)
    dom = (domain or "").strip().rstrip(".")
    zone = derive_hosted_zone(dom, hosted_zone_name)
    return InitSpec(
        slug=slug,
        title=derive_title(slug),
        stack_name=stack,
        bucket_prefix=stack.lower(),
        cookie_prefix=cookie,
        site_cookie=f"{cookie}_site",
        github_owner=owner,
        domain=dom,
        hosted_zone_name=zone,
        auth_mode=auth_mode,
        db_mode=db_mode,
    )


def replace_identifiers(text: str, spec: InitSpec) -> str:
    """Apply canonical template -> service identifier replacements."""
    out = text
    out = out.replace("srmccray/project-template", f"{spec.github_owner}/{spec.slug}")
    out = out.replace("ProjectTemplateStack", spec.stack_name)
    out = out.replace("projecttemplatestack", spec.bucket_prefix)
    out = out.replace("Project Template", spec.title)
    out = out.replace("project-template", spec.slug)
    out = out.replace('"pt_site"', f'"{spec.site_cookie}"')
    out = out.replace("pt_site", spec.site_cookie)
    out = out.replace('COOKIE_PREFIX: "pt"', f'COOKIE_PREFIX: "{spec.cookie_prefix}"')
    out = out.replace('cookie_prefix: str = "pt"', f'cookie_prefix: str = "{spec.cookie_prefix}"')
    return out


def rewrite_clients_manifest(spec: InitSpec) -> str:
    """Render config/clients.<slug>.json with the target domain and localhost callbacks."""
    host = spec.domain or f"{spec.slug}.stephenmccray.com"
    payload = {
        "clients": [
            {
                "client_id": f"{spec.slug}-web",
                "display_name": spec.title,
                "redirect_uris": [
                    f"https://{host}/api/v1/auth/callback",
                    "http://localhost:5173/api/v1/auth/callback",
                    "http://127.0.0.1:8100/api/v1/auth/callback",
                ],
                "allowed_scopes": ["openid", "profile", "email", "offline_access"],
                "allowed_auth_methods": ["google"],
                "logo_url": None,
                "accent_color": "#2563eb",
                "is_public": True,
            }
        ]
    }
    return json.dumps(payload, indent=2) + "\n"


def prune_pyproject_db(text: str) -> str:
    """Remove SQLAlchemy/Alembic dependencies and source_root entries for --db none."""
    lines = [
        line for line in text.splitlines(keepends=True) if not any(dep in line for dep in DB_DEPS)
    ]
    joined = "".join(lines)
    return joined.replace(', "alembic"', "").replace('"alembic", ', "")


def rewrite_deploy_workflow(text: str, spec: InitSpec) -> str:
    """Adjust deploy.yml flags for selected auth_mode and db_mode."""
    out = replace_identifiers(text, spec)
    if spec.auth_mode != "owner-private":
        out = out.replace(
            'smoke-spa-expect-redirect: "/api/v1/auth/resume"',
            'smoke-spa-expect-redirect: ""',
        )
    if spec.db_mode == "none":
        out = out.replace("      - 'alembic/**'\n", "")
        out = out.replace("      - 'alembic.ini'\n", "")
        out = out.replace("      run-migrations: true\n", "      run-migrations: false\n")
        out = out.replace("      run-migrations: true", "      run-migrations: false")
        if "smoke-check-db:" not in out:
            out = out.replace(
                "      run-migrations: false\n",
                "      run-migrations: false\n      smoke-check-db: false\n",
            )
    return out


def rewrite_ci_workflow(text: str, spec: InitSpec) -> str:
    """Adjust ci.yml for selected db_mode (dropping Postgres service & Alembic step when none)."""
    out = replace_identifiers(text, spec)
    if spec.db_mode != "none":
        return out
    out = re.sub(
        r"\n    services:\n      postgres:.*?\n    steps:",
        "\n    steps:",
        out,
        flags=re.DOTALL,
    )
    out = re.sub(
        r"\n      - name: Verify Alembic upgrade, downgrade, and re-upgrade on PostgreSQL 16\n"
        r"        env:.*?\n          uv run alembic upgrade head\n",
        "\n",
        out,
        flags=re.DOTALL,
    )
    return out


def prune_feature_and_bdd_db(feature_text: str, bdd_text: str) -> tuple[str, str]:
    """Rewrite backend BDD feature and steps for --db none."""
    new_feature = feature_text.replace(
        "  Scenario: Health probe reports readiness without waking the DB unless check_db=true\n"
        '    Given the FastAPI app created by "create_app"\n'
        '    When a client requests "GET /healthz" without "check_db=true" and with "check_db=true"\n'
        '    Then "/healthz" returns 200 without querying the database and "/healthz?check_db=true" reports db="ok"\n',
        "  Scenario: Health probe reports readiness with database disabled\n"
        '    Given the FastAPI app created by "create_app"\n'
        '    When a client requests "GET /healthz"\n'
        '    Then "/healthz" returns 200 with database="none"\n',
    )
    new_bdd = (
        bdd_text.replace(
            '@when(\'a client requests "GET /healthz" without "check_db=true" and with "check_db=true"\')\n'
            "def when_call_healthz(bdd_ctx: dict[str, Any]) -> None:\n"
            '    cli: TestClient = bdd_ctx["client"]\n'
            '    bdd_ctx["h_live"] = cli.get("/healthz")\n'
            '    bdd_ctx["h_db"] = cli.get("/healthz?check_db=true")\n\n\n'
            "@then(\n"
            '    \'"/healthz" returns 200 without querying the database and "/healthz?check_db=true" reports db="ok"\'\n'
            ")\n"
            "def then_verify_healthz(bdd_ctx: dict[str, Any]) -> None:\n"
            '    assert bdd_ctx["h_live"].status_code == 200\n'
            '    assert "db" not in bdd_ctx["h_live"].json()\n'
            '    assert bdd_ctx["h_db"].status_code == 200\n'
            '    assert bdd_ctx["h_db"].json()["db"] == "ok"\n',
            "@when('a client requests \"GET /healthz\"')\n"
            "def when_call_healthz(bdd_ctx: dict[str, Any]) -> None:\n"
            '    bdd_ctx["h_live"] = bdd_ctx["client"].get("/healthz")\n\n\n'
            '@then(\'"/healthz" returns 200 with database="none"\')\n'
            "def then_verify_healthz(bdd_ctx: dict[str, Any]) -> None:\n"
            '    assert bdd_ctx["h_live"].status_code == 200\n'
            '    assert bdd_ctx["h_live"].json()["database"] == "none"\n',
        )
        .replace("        database_url=f\"sqlite+aiosqlite:///{tmp_path / 'bdd.db'}\",\n", "")
        .replace(
            "            database_url=f\"sqlite+aiosqlite:///{tmp_path / f'{mode}.db'}\",\n", ""
        )
    )
    return new_feature, new_bdd


def build_external_checklist(spec: InitSpec) -> list[str]:
    """Return ordered human/agent AWS, GitHub, and identity-service provisioning steps."""
    steps = [
        (
            f"1. Register OIDC client manifest config/clients.{spec.slug}.json in "
            "srmccray/identity-service."
        ),
        (
            f"2. Bootstrap AWS OIDC roles by deploying {spec.stack_name}OidcRoles "
            f"for {spec.github_owner}/{spec.slug}."
        ),
        (
            f"3. Populate SSM SecureStrings under /{spec.slug}/prod/: "
            "BFF_STATE_SIGNING_KEY"
            + (", OWNER_EMAILS" if spec.auth_mode != "multi-user" else "")
            + (", DATABASE_URL" if spec.db_mode == "postgres" else "")
            + "."
        ),
    ]
    if spec.auth_mode == "owner-private":
        steps.append(
            "4. Run first CDK deploy with firstDeploy=true and sync CloudFront KVS keys via "
            "`python -m identity_client.site_key_ops sync`."
        )
    else:
        steps.append("4. Run first CDK deploy with firstDeploy=true.")
    steps.append(
        "5. Set GitHub repository vars (ENABLE_CDK_DEPLOY, ENABLE_SMOKE_CHECK"
        + (f", DOMAIN_NAME={spec.domain}" if spec.domain else "")
        + ") & secrets (AWS_DEPLOY_ROLE_ARN, AWS_PREFLIGHT_ROLE_ARN), then run "
        "`uv run platform-ci branch-protection --apply`."
    )
    return steps
