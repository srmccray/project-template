# project-template

**An evergreen SpecOps serverless full-stack project template pre-wired with `identity-service` BFF auth + CloudFront `viewerGate`, `@srmccray/platform-cdk`, and `platform-ci`.** Designed for both autonomous coding agents and human engineers to spin up production-ready services in minutes without re-assembling boilerplate.

Live documentation: **[https://srmccray.github.io/project-template/](https://srmccray.github.io/project-template/)**

> **For AI coding agents:** Created a new repo from this template? Start with the [Agent Onboarding Playbook](docs/how-to/agent-new-project-onboarding.md) and run `scripts/init_project.py --json` first. Working in an already-initialized service? See [Add a Vertical Slice](docs/how-to/add-a-vertical-slice.md) and [Runtime & CDK Contracts](docs/reference/architecture-and-runtime-contracts.md).

---

## Polyrepo & Runtime Architecture

```mermaid
flowchart TD
    USER["Browser (React 18 + Vite)"] -->|HTTPS| CF["CloudFront + S3 OAC"]
    CF -->|"viewerGate (owner-private)"| KVS["CloudFront KeyValueStore"]
    CF -->|"/api/* & /healthz"| HTTP["HTTP API v2 -> ARM64 Container Lambda"]
    HTTP -->|BFF OIDC PKCE + JWKS| ID["identity-service (identity-client 0.4.0)"]
    HTTP -->|Async SQLAlchemy + NullPool| DB["PostgreSQL 16 / Neon (optional)"]
    CDK["@srmccray/platform-cdk (40-char SHA)"] -->|Composes| CF
    CI["platform-ci (40-char SHA)"] -->|Verifies & Deploys| HTTP
```

| Layer / Repo | Responsibility |
|---|---|
| `srmccray/project-template` (this repo) | Service skeleton: FastAPI BFF app, React/Vite shell, CDK stack composition, Alembic, Dockerfile, `init_project.py`, `dev.py` |
| `srmccray/identity-service` (`identity-client`) | Hosted OIDC/JWKS identity provider + stateless encrypted cookie BFF & CloudFront `viewerGate` SDK |
| `srmccray/platform-cdk` | SHA-pinned AWS CDK constructs (CloudFront + S3 OAC, ARM64 container Lambda, HTTP API, OIDC roles, CloudWatch alarms) |
| `srmccray/platform-ci` | SHA-pinned CI workflows, `invariants`, `supply-chain`, `specops-guard`, ARM64 Trivy verification, `platform-pins/*` auto-bumps |

---

## Authorization & Database Modes

`project-template` runs the full fail-closed superset on `main` (`--auth owner-private --db postgres`) and lets you tailor your new service at initialization time:

| Flag | Option | Runtime Behavior |
|---|---|---|
| `--auth` | `owner-private` *(default)* | Edge `viewerGate` + BFF `owner_emails` allowlist; unauthenticated page requests redirect to `/api/v1/auth/resume` |
| `--auth` | `public-with-owner` | Public read routes plus `require_user` / `owner_emails` gating on mutating or owner routes (no edge `viewerGate`) |
| `--auth` | `multi-user` | Any valid `identity-service` principal admitted; no owner allowlist or edge `viewerGate` |
| `--db` | `postgres` *(default)* | Async SQLAlchemy 2.0 (`NullPool` on Lambda) + Alembic migrations (`compose.dev.yml` for local Postgres 16) |
| `--db` | `none` | Prunes `sqlalchemy`, `alembic`, `database.py`, `migrate.py`, `compose.dev.yml`, and DB CI/deploy steps |

---

## Quickstart: Spin Up a New Service

1. **Create and clone** from the GitHub template:
   ```bash
   gh repo create srmccray/<slug> --template srmccray/project-template --private --clone
   cd <slug>
   ```
2. **Sync toolchains & initialize** (`init_project.py` rewrites names, prunes disabled options, resets `docs/project/{product,user_stories,backlog}`, preserves `ADR-0001`–`0018`, removes itself, and prints an `external_checklist`):
   ```bash
   uv sync --locked --dev
   npm --prefix web ci --ignore-scripts
   npm --prefix infra ci --ignore-scripts
   uv run python scripts/init_project.py \
     --name <kebab-slug> \
     --domain <fqdn> \
     --auth owner-private \
     --db postgres \
     --json
   ```
3. **Verify & commit**, then follow [External AWS, Identity, and GitHub Bootstrap](docs/how-to/external-aws-and-github-bootstrap.md):
   ```bash
   uv run spec-ops health && uv run platform-ci invariants --all && uv run pytest
   git add -A && git commit -m "chore: initialize service from project-template"
   ```

---

## Local Development & Verification

```bash
uv run python scripts/dev.py doctor --json   # Verify Python, uv, Node, npm, Docker
uv run python scripts/dev.py up              # Optional Postgres + FastAPI (:8100) + Vite (:5173)
uv run pytest                                # Backend unit, Hypothesis property, and pytest-bdd suites
npm --prefix web run lint && npm --prefix web run typecheck && npm --prefix web test && npm --prefix web run test:e2e
npm --prefix infra test && (cd infra && npx cdk synth --quiet)
```

---

## Documentation Map (Diataxis)

- **Tutorials**: [Getting Started & First Vertical Slice](docs/tutorials/01-getting-started.md)
- **How-To Guides**: [Agent Onboarding](docs/how-to/agent-new-project-onboarding.md) · [Add a Vertical Slice](docs/how-to/add-a-vertical-slice.md) · [Local Dev & Debugging](docs/how-to/local-development-and-debugging.md) · [External AWS & GitHub Bootstrap](docs/how-to/external-aws-and-github-bootstrap.md)
- **Reference**: [`init_project.py` & `dev.py` CLI](docs/reference/init-project-cli.md) · [Runtime, API & CDK Contracts](docs/reference/architecture-and-runtime-contracts.md) · [SpecOps CLI](docs/reference/cli.md)
- **Explanation**: [Architecture & Polyrepo Model](docs/explanation/architecture-and-polyrepo-model.md) · [Project Management as Code](docs/explanation/project-management-as-code.md)
- **Governance & Agent Manuals**: [docs/index.md](docs/index.md) · [AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) · [GEMINI.md](GEMINI.md) · [.cursorrules](.cursorrules)
