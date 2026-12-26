# How-To: Local Development & Debugging

Run, test, and debug the full stack locally without AWS credentials or a deployed `identity-service`.

## 1. Check Toolchain Readiness

```bash
uv run python scripts/dev.py doctor --json
```

Pass `--require-docker` if you want non-zero exit when Docker is unavailable.

## 2. Run Locally (SQLite vs PostgreSQL 16)

- **Zero-Docker SQLite mode**: Copy `.env.example` to `.env`, then start without Postgres:
  ```bash
  uv run python scripts/dev.py up --no-db
  ```
- **PostgreSQL 16 mode** (via digest-pinned `compose.dev.yml`, `postgres:16@sha256:...` on `127.0.0.1:5432`):
  ```bash
  uv run python scripts/dev.py up
  ```
  `dev.py up` starts Postgres if present, runs `uv run alembic upgrade head`, and runs Uvicorn (`:8100`) alongside Vite (`:5173`), proxying `/api/*` and `/healthz` from Vite to FastAPI.

## 3. Offline Authentication Testing

All backend unit and BDD tests run completely offline using helpers from `identity_client.testing`:
- `LocalIssuer(issuer=..., audience=...)`: Mints real EdDSA authorization codes & ID tokens and provides `.verifier()` + `.mock_transport()`.
- `SiteKeyRing.generate(now)`: Mints edge cookie signing keys tested with `verify_site_token`.
- `create_test_principal_dependency(TestPrincipal(...))`: Overrides `require_user` cleanly via FastAPI `dependency_overrides`.

## 4. Accessibility & Mutation Testing

```bash
npm --prefix web run test:e2e                  # Playwright Chromium + @axe-core/playwright (light & dark WCAG 2.1 AA)
uv run mutmut run                              # Mutate core domain modules
uv run mutmut results --all true > /tmp/mutmut-results.txt
uv run platform-ci mutation-gate --results-file /tmp/mutmut-results.txt --min-score 80 --require-mutants
```

## 5. Troubleshooting Common Failures

| Error | Cause | Fix |
|---|---|---|
| `web/openapi.json is stale` | FastAPI routes/schemas changed without re-export | Run `uv run python scripts/export_openapi.py` |
| `SpecOps-Task trailer(s) ... do not reference an active Refined task` | Branch commits lack `SpecOps-Task: TASK-XXXX` or task isn't `Refined` on `main` | Merge refinement PR to `main` first and amend commits with `SpecOps-Task: TASK-XXXX` |
| `supply-chain` rejects `node-pins` | `npm install <git-url>` wrote `github:` shorthand | Use `npm pkg set "dependencies.@srmccray/platform-cdk=git+https://..."` + `npm install --ignore-scripts` |
| `file-limits` error/warning | File reaches `>=400` (`>=500` fail) lines | Split helpers into single-responsibility modules |
| `Constitution Drift Error` | `AGENTS.md` / `docs/operating-manual.md` out of sync with `specops.toml` | Run `uv run spec-ops constitution sync` |
