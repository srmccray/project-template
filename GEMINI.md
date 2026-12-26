# Antigravity Operating Rules — project-template

Welcome to **project-template**, governed by **SpecOps** Project Management as Code (PMaC).
See [docs/index.md](docs/index.md) for full Diataxis guides, [docs/how-to/add-a-vertical-slice.md](docs/how-to/add-a-vertical-slice.md) for day-2 implementation, and `AGENTS.md` for the complete constitution.

## 0. Agent Orientation
- **New repository from `srmccray/project-template`**: If `scripts/init_project.py` exists, run `uv run python scripts/init_project.py --name <kebab-slug> [--domain <fqdn>] --auth owner-private --db postgres --json` first (`docs/how-to/agent-new-project-onboarding.md`).
- **Active development**: Work on `feat/<task>` branches with `SpecOps-Task: TASK-XXXX` trailers referencing a `Refined` task on `main`.

## 1. Architecture & Directory Map
- `src/core/`: Pure domain validation (`domain.py`), `Settings`, SSM overlay, `database.py`, `problems.py`.
- `src/composition/`: FastAPI `create_app()`, `identity-client` BFF (`auth.py`), `runtime_config.py`.
- `web/`: React 18 + strict TS + Vite shell, Vitest unit tests, Playwright + axe WCAG 2.1 AA E2E.
- `infra/`: SHA-pinned `@srmccray/platform-cdk` stack (`ServiceStack`, `GitHubOidcRoleStack`).
- `scripts/` & `alembic/`: Local DX (`dev.py`), OpenAPI export (`export_openapi.py`), migrations.

## 2. Hard Invariants
1. **File Length Limit (`<500` lines, `<400` warning)** (`ADR-0002`).
2. **Blackbox Frontdoor Verification** (`ADR-0003`, `ADR-0006`): `pytest` + `pytest-bdd` via public APIs, `LocalIssuer`, and `TestPrincipal`.
3. **Strict Backlog Isolation** (`ADR-0005`): Never modify `docs/project/backlog/` on `feat/*` branches.
4. **Toolchain & Supply-Chain** (`ADR-0011`, `ADR-0014`): Always use `uv run ...` and `npm --ignore-scripts`; pin by 40-char SHA / `@sha256:`.
5. **Hexagonal BCs & Property/Mutation Testing** (`ADR-0007`, `ADR-0009`): `core` -> `composition` dependency direction only; Hypothesis `@given(...)` + `>=80%` `mutmut` score.

## 3. Preflight Verification
```bash
uv lock --check
uv run spec-ops constitution check
uv run spec-ops health
uv run platform-ci invariants --all
uv run platform-ci supply-chain
uv run platform-ci specops-guard --check-graph
uv run ruff check src tests scripts lambda_handler.py && uv run ruff format --check src tests scripts lambda_handler.py
uv run mypy src scripts lambda_handler.py
uv run pytest
uv run python scripts/export_openapi.py --check
npm --prefix web run lint && npm --prefix web run typecheck && npm --prefix web test
npm --prefix infra test
```

## 4. Common Pitfalls
- Instantiate test `Settings(..., _env_file=None  # type: ignore[call-arg])` so `.env` never leaks into tests.
- Run `uv run python scripts/export_openapi.py` after any route/schema edit.
- Keep `docs/reference/architecture-and-runtime-contracts.md` in sync with `Settings` fields and HTTP routes (`tests/test_docs_drift.py`).
