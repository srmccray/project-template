# How-To: Agent New Project Onboarding

Follow this playbook when spinning up a brand-new repository from `srmccray/project-template`.

## 0. Create & Sync the Repository

```bash
gh repo create <owner>/<slug> --template srmccray/project-template --private --clone
cd <slug>
uv sync --locked --dev
npm --prefix web ci --ignore-scripts
npm --prefix infra ci --ignore-scripts
uv run python scripts/dev.py doctor --json
```

## 1. Choose Auth & Database Options

| Option | Values | When to choose |
|---|---|---|
| `--auth` | `owner-private` *(default)* | Single-owner private app gated at CloudFront edge (`viewerGate`) + BFF `owner_emails` allowlist |
| `--auth` | `public-with-owner` | Public read access plus owner-only sign-in for mutating/admin endpoints (no edge `viewerGate`) |
| `--auth` | `multi-user` | Any authenticated `identity-service` user admitted; no owner allowlist or edge `viewerGate` |
| `--db` | `postgres` *(default)* | Stateful service using Async SQLAlchemy 2.0 + Alembic migrations (`compose.dev.yml` locally, Neon in prod) |
| `--db` | `none` | Stateless service; prunes SQLAlchemy, Alembic, `database.py`, `migrate.py`, and DB CI/deploy steps |

## 2. Dry-Run and Execute `scripts/init_project.py`

Preview planned edits without modifying disk, then run live with `--json`:

```bash
uv run python scripts/init_project.py \
  --name <kebab-slug> \
  --domain <fqdn> \
  --auth owner-private \
  --db postgres \
  --dry-run --json

uv run python scripts/init_project.py \
  --name <kebab-slug> \
  --domain <fqdn> \
  --auth owner-private \
  --db postgres \
  --json
```

`init_project.py` rewrites identifiers across Python, TypeScript, CDK, and GitHub workflows, generates `config/clients.<slug>.json`, resets `docs/project/{product,user_stories,backlog}` while preserving `ADR-0001`–`0018`, regenerates downstream `README.md` / `docs/index.md` / `web/openapi.json`, removes itself, and prints `external_checklist`.

## 3. Verify & Commit Initial Baseline

```bash
uv run spec-ops constitution check
uv run spec-ops health
uv run platform-ci invariants --all
uv run platform-ci supply-chain
uv run platform-ci specops-guard --check-graph
uv run pytest
git add -A && git commit -m "chore: initialize <kebab-slug> from project-template"
```

Next: complete [External AWS, Identity, and GitHub Bootstrap](external-aws-and-github-bootstrap.md), then shape your first domain PRD and vertical slices via [Add a Vertical Slice](add-a-vertical-slice.md).

## 4. Pitfalls & Guardrails

| Pitfall | Remedy |
|---|---|
| `npm install <git-url>` writes `github:` shorthand | Always use `npm pkg set` with `git+https://github.com/srmccray/<repo>.git#<40-hex>` + `npm install --ignore-scripts` |
| Missing `SpecOps-Task: TASK-XXXX` on `feat/*` PRs | Merge a refinement PR to `main` first (`status: Refined`), then reference `TASK-XXXX` in every non-docs commit |
| `web/openapi.json is stale` in CI | Run `uv run python scripts/export_openapi.py` after any FastAPI route/model edit |
| `mypy` error on `Settings(..., _env_file=None)` | Add `# type: ignore[call-arg]` when passing `_env_file=None` |
| Editing `docs/project/backlog/**` on `feat/*` | Keep `backlog/` untouched on feature branches (`ADR-0005`); close tasks in a separate `chore/` PR after merge |
