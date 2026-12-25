# CLI Reference: `init_project.py` and `dev.py`

## `scripts/init_project.py`

One-shot non-interactive initializer for repositories created from `srmccray/project-template`.

| Flag | Default | Description |
|---|---|---|
| `--name` | *(required)* | Kebab-case service slug (`2..40` chars, not `project-template`). |
| `--stack-name` | `<Pascal>Stack` | CloudFormation stack prefix. |
| `--cookie-prefix` | Derived initials | Session cookie prefix (`pt` -> `<prefix>`). |
| `--domain` | `""` | Optional custom FQDN. |
| `--hosted-zone-name` | Last 2 labels of `--domain` | Optional Route53 hosted zone override. |
| `--github-owner` | `srmccray` | GitHub org/user owner for CI/OIDC config. |
| `--auth` | `owner-private` | One of `owner-private`, `public-with-owner`, `multi-user`. |
| `--db` | `postgres` | One of `postgres`, `none`. |
| `--skip-lock` | `false` | Skip running `uv lock` after pruning DB dependencies. |
| `--dry-run` | `false` | Print planned edits/removals without modifying disk. |
| `--json` | `false` | Emit structured JSON output including `external_checklist`. |

## `scripts/dev.py`

- `uv run python scripts/dev.py doctor [--json] [--require-docker]` — verify local Python (`>=3.13`), `uv`, `node`, `npm`, and `docker`.
- `uv run python scripts/dev.py up [--no-db] [--api-port 8100] [--web-port 5173]` — start Postgres (`compose.dev.yml`), run Alembic migrations, and launch FastAPI + Vite.
