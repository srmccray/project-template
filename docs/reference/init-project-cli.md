# CLI Reference: `scripts/init_project.py`, `scripts/dev.py`, and Utility Scripts

## `scripts/init_project.py`

Non-interactive one-shot initializer for repositories created from `srmccray/project-template`.

```bash
uv run python scripts/init_project.py \
  --name <kebab-slug> \
  [--stack-name <PascalStack>] \
  [--cookie-prefix <short>] \
  [--domain <fqdn>] \
  [--hosted-zone-name <zone>] \
  [--github-owner <owner>] \
  [--auth owner-private|public-with-owner|multi-user] \
  [--db postgres|none] \
  [--root <dir>] \
  [--skip-lock] \
  [--dry-run] \
  [--json]
```

| Flag | Default | Description |
|---|---|---|
| `--name` | *(required)* | Kebab-case service slug (`^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`, `2..40` chars, not `project-template`). |
| `--stack-name` | `<Pascal>Stack` | PascalCase CloudFormation stack prefix (`^[A-Z][A-Za-z0-9]*$`). |
| `--cookie-prefix` | Derived initials | Session cookie prefix (`^[a-z][a-z0-9_]{0,11}$`, e.g., `habit-tracker` -> `ht`). |
| `--domain` | `""` | Optional custom FQDN (e.g., `habits.example.com`). |
| `--hosted-zone-name` | Apex of `--domain` | Route53 hosted zone override (defaults to last 2 labels of `--domain`). |
| `--github-owner` | `srmccray` | GitHub org/user owner for CI workflows, OIDC config, and branch protection. |
| `--auth` | `owner-private` | Authorization posture: `owner-private`, `public-with-owner`, or `multi-user`. |
| `--db` | `postgres` | Database option: `postgres` (SQLAlchemy + Alembic) or `none` (DB-free pruning). |
| `--root` | Repo root | Target repository directory (defaults to parent of `scripts/`). |
| `--skip-lock` | `false` | Skip running `uv lock` after pruning DB dependencies (`--db none`). |
| `--dry-run` | `false` | Compute and emit planned edits/removals without modifying disk. |
| `--json` | `false` | Emit machine-readable JSON summary including `external_checklist`. |

### `--json` Output Schema

```json
{
  "ok": true,
  "dry_run": false,
  "service_name": "habit-tracker",
  "stack_name": "HabitTrackerStack",
  "auth_mode": "owner-private",
  "db_mode": "postgres",
  "domain": "habits.example.com",
  "hosted_zone_name": "example.com",
  "updated_files": ["..."],
  "removed_paths": ["..."],
  "external_checklist": ["1. ...", "2. ...", "3. ...", "4. ...", "5. ..."]
}
```

### Pruning & Self-Cleanup Behavior

- **`--db none`**: Removes `alembic.ini`, `alembic/`, `scripts/migrate.py`, `src/core/database.py`, `compose.dev.yml`; removes DB packages from `pyproject.toml`; strips Postgres CI service and Alembic migration steps from workflows; regenerates `web/openapi.json`.
- **PMaC Reset**: Preserves `ADR-0001`–`0018`, empties template stories/tasks/PRDs, resets `PERSONAS.md`, `PRIORITY.md`, `ROADMAP.md`, and `REGISTRY.md`, and renders fresh downstream `README.md` and `docs/index.md`.
- **Self-Removal**: Deletes `scripts/init_project.py`, `scripts/init_transforms.py`, `scripts/init_docs_templates.py`, initializer tests/BDD specs, and template-only onboarding/CLI docs.

---

## `scripts/dev.py`

```bash
uv run python scripts/dev.py doctor [--json] [--require-docker]
uv run python scripts/dev.py up [--no-db] [--api-port 8100] [--web-port 5173]
```

| Subcommand | Flags | Description |
|---|---|---|
| `doctor` | `--json`, `--require-docker` | Inspects Python (`>=3.13`), `uv`, `node`, `npm`, and `docker`; returns exit code `0` when all required tools are present. |
| `up` | `--no-db`, `--api-port`, `--web-port` | Starts `compose.dev.yml` Postgres (unless `--no-db`), runs `alembic upgrade head`, and runs Uvicorn + Vite concurrently. |

---

## Utility Scripts

- **`scripts/export_openapi.py [--check]`**: Writes or drift-checks deterministic `web/openapi.json` from `create_app()`.
- **`scripts/migrate.py [--target head]`**: Applies Alembic migrations synchronously against `DATABASE_URL_UNPOOLED` or `DATABASE_URL` (`migrate.yml` / Lambda hooks).
