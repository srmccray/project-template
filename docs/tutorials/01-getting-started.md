# Tutorial 01: Local Setup & Your First Vertical Slice

This tutorial walks through running `project-template` offline and adding a complete vertical slice across backend domain logic, FastAPI, OpenAPI TypeScript generation, and the React shell.

## Prerequisites

- Python `3.13+` and `uv`
- Node.js `22+` and `npm`
- Optional: Docker (for local PostgreSQL 16 via `compose.dev.yml`; SQLite works out of the box)

## Step 1: Install Locked Dependencies & Inspect Toolchain

```bash
uv sync --locked --dev
npm --prefix web ci --ignore-scripts
npm --prefix infra ci --ignore-scripts
uv run python scripts/dev.py doctor --json
```

All required checks (`python`, `uv`, `node`, `npm`) should report `"available": true`.

## Step 2: Run the Existing Test Suites Offline

No AWS account or live `identity-service` is required to run the full verification suite:

```bash
uv run pytest
npm --prefix web test
npm --prefix web run test:e2e
npm --prefix infra test
```

## Step 3: Build a Thin Vertical Slice

1. **Pure core rule (`src/core/`)**: Add a pure validation or transformation helper in `src/core/domain.py` with zero infrastructure imports (enforced by `platform-ci invariants --all`), plus a Hypothesis `@given(...)` property test in `tests/`.
2. **Authenticated FastAPI route (`src/composition/app.py`)**: Register the route on `api = APIRouter(prefix="/api/v1", dependencies=[Depends(require_user)])` so `identity-client` verifies the session cookie. Test it blackbox-style with `LocalIssuer` in `tests/test_app_and_auth.py`.
3. **Sync the OpenAPI contract (`web/openapi.json`)**:
   ```bash
   uv run python scripts/export_openapi.py
   ```
4. **Consume typed response in React (`web/src/api/`)**: Run `npm --prefix web run typecheck` (which regenerates `web/src/api/dist/schema.generated.ts`) and call the endpoint with `apiFetch` in `web/src/api/session.ts`, which automatically attaches `X-CSRF-Token` on unsafe methods and refreshes once on `401`.
5. **Document & verify**: If you added a `Settings` field or HTTP route, record it in [Architecture & Runtime Contracts](../reference/architecture-and-runtime-contracts.md) and run:
   ```bash
   uv run spec-ops health && uv run platform-ci invariants --all && uv run pytest
   ```
