# Claude Code Operating Guidelines — project-template

Welcome to **project-template**, governed by **SpecOps** Project Management as Code (PMaC).
Start with [docs/index.md](docs/index.md) for architecture contracts, [docs/how-to/add-a-vertical-slice.md](docs/how-to/add-a-vertical-slice.md) for feature development, and `AGENTS.md` for the full system constitution.

## 0. Agent Orientation
- **New service spun up from `srmccray/project-template`**: If `scripts/init_project.py` is still present, run `uv run python scripts/init_project.py --name <kebab-slug> [--domain <fqdn>] --auth owner-private --db postgres --json` before shaping domain features (`docs/how-to/agent-new-project-onboarding.md`).
- **Feature work in an initialized service**: Shape `docs/project/` specs (`PERSONAS.md` -> `PRD` -> `US` -> `TASK`), merge refinement PRs to `main`, then build vertical slices on `feat/<task>` branches.

## 1. Architecture & Directory Map
- `src/core/`: Pure domain validators (`domain.py`, zero infra imports), Pydantic `Settings`, SSM overlay, RFC 9457 `problems.py`, and async SQLAlchemy `database.py` (`NullPool` on Lambda).
- `src/composition/`: FastAPI composition root (`app.py`), `identity-client` BFF routes & principal dependency (`auth.py`), and `runtime_config.py`.
- `web/`: React 18 + strict TypeScript + Vite shell consuming `web/openapi.json` via `openapi-typescript`, tested with Vitest and Playwright + `@axe-core/playwright`.
- `infra/`: AWS CDK v2 stack (`ServiceStack` + `GitHubOidcRoleStack`) composed from SHA-pinned `@srmccray/platform-cdk`.
- `alembic/` & `lambda_handler.py`: Async Alembic migrations and Mangum AWS Lambda entrypoint.

## 2. Hard Invariants
1. **File Length Limit (`<500` lines, `<400` warning)** (`ADR-0002`).
2. **Blackbox Frontdoor Verification** (`ADR-0003`): Test via public APIs (`create_app`), CLI frontdoors, `LocalIssuer`, and `TestPrincipal` — zero private mocks.
3. **Strict Backlog Isolation** (`ADR-0005`): Never edit `docs/project/backlog/` on `feat/*` branches; include `SpecOps-Task: TASK-XXXX` in commits.
4. **UV & Node Supply-Chain** (`ADR-0011`, `ADR-0014`): Use `uv run ...` only; pin Actions/packages by 40-char SHA or `@sha256:`; run npm with `--ignore-scripts`.
5. **Bounded Contexts & Mutation Score** (`ADR-0007`, `ADR-0009`): `core` never imports `composition`; core domain modules maintain `>=80%` `mutmut` kill score.

## 3. Verification Commands
```bash
uv lock --check
uv run spec-ops constitution check
uv run spec-ops health
uv run platform-ci invariants --all
uv run platform-ci supply-chain
uv run platform-ci specops-guard --check-graph
uv run ruff check src tests scripts lambda_handler.py
uv run ruff format --check src tests scripts lambda_handler.py
uv run mypy src scripts lambda_handler.py
uv run pytest
uv run python scripts/export_openapi.py --check
npm --prefix web run lint && npm --prefix web run typecheck && npm --prefix web test && npm --prefix web run test:e2e
npm --prefix infra test
```

## 4. Common Pitfalls
- Pass `_env_file=None  # type: ignore[call-arg]` when instantiating `Settings(...)` in tests/scripts.
- Re-run `uv run python scripts/export_openapi.py` whenever FastAPI routes or schemas change.
- Update `docs/reference/architecture-and-runtime-contracts.md` whenever adding `Settings` fields or HTTP routes (`tests/test_docs_drift.py` enforces parity).
