# How-To: Add a Vertical Slice

Use this day-2 workflow when implementing a new domain feature in an initialized service. Keep every slice thin, blackbox-tested, and under 500 lines per file (`<400` recommended).

## 1. Add or Extend a Bounded Context (`src/`)

- Put pure business rules, value objects, and validators in `src/<bc>/domain.py` with **zero infrastructure imports** (`sqlalchemy`, `boto3`, `httpx`, `fastapi`).
- Declare new bounded contexts in `pyproject.toml`:
  - `[tool.hatch.build.targets.wheel].packages`
  - `[tool.platform_ci.invariants]` `bc_names` and `allowed_bc_deps`
  - `[tool.mutmut].only_mutate` (paired with Hypothesis property tests in `tests/` targeting `>=80%` mutant kill score)
- Register the component in `specops.toml` (`[[components]]`).

## 2. Add Database Models & Alembic Migrations (`--db postgres`)

1. Subclass `Base` (`src/core/database.py`) and import your models in `alembic/env.py`.
2. Generate or write a migration revision in `alembic/versions/` with both `upgrade()` and `downgrade()`.
3. Verify locally against PostgreSQL 16 (and CI runs this automatically on every PR):
   ```bash
   uv run alembic upgrade head
   uv run alembic downgrade base
   uv run alembic upgrade head
   ```

## 3. Add FastAPI Routes & Error Handlers (`src/composition/app.py`)

- Mount authenticated routes on `api = APIRouter(prefix="/api/v1", dependencies=[Depends(require_user)])`.
- Raise `ProblemError(status_code=..., title=..., detail=...)` from `core.problems` for RFC 9457 JSON errors.
- Test routes end-to-end with `TestClient(create_app(...))`, `identity_client.testing.LocalIssuer`, and `create_test_principal_dependency` — never mock private internals.

## 4. Export OpenAPI & Wire the React Shell (`web/`)

```bash
uv run python scripts/export_openapi.py
npm --prefix web run typecheck
```

Use `apiFetch<T>` from `web/src/api/session.ts` for `/api/v1/*` requests so `csrf_token` headers and single-flight `/api/v1/auth/refresh` retries work automatically. Add Vitest unit tests and keep Playwright + axe WCAG 2.1 AA checks green.

## 5. Optional: Add Scheduled EventBridge Jobs

Scheduled jobs are omitted by default:
1. Add `createScheduledInvocation` targeting `liveAlias` in `infra/lib/service-stack.ts`.
2. Route `{"job": "<name>"}` events in `lambda_handler.py` before delegating HTTP payloads to `Mangum`.

## 6. Keep Docs in Sync

Update [Architecture & Runtime Contracts](../reference/architecture-and-runtime-contracts.md) for any new `Settings` env vars or HTTP routes (`tests/test_docs_drift.py` fails on drift).
