# project-template Documentation

Full-stack serverless project template pre-wired with `identity-service` BFF auth + CloudFront `viewerGate`, `@srmccray/platform-cdk`, and `platform-ci` SpecOps governance.

## Agent & Engineer Orientation

| You are… | Start here |
|---|---|
| Spinning up a **new service** from `srmccray/project-template` | [Agent New Project Onboarding](how-to/agent-new-project-onboarding.md) -> [CLI Reference](reference/init-project-cli.md) -> [External AWS & GitHub Bootstrap](how-to/external-aws-and-github-bootstrap.md) |
| Learning the stack offline & adding a first slice | [Tutorial: Getting Started & First Vertical Slice](tutorials/01-getting-started.md) |
| Building domain features, APIs, migrations, or UI in an initialized service | [Add a Vertical Slice](how-to/add-a-vertical-slice.md) & [Runtime, API & CDK Contracts](reference/architecture-and-runtime-contracts.md) |
| Debugging local Postgres, offline auth tests, or CI gates | [Local Development & Debugging](how-to/local-development-and-debugging.md) |
| Understanding the 4-repo polyrepo design & security model | [Explanation: Architecture & Polyrepo Model](explanation/architecture-and-polyrepo-model.md) |

---

## Diataxis Documentation Quadrants

### Tutorials (Learning-Oriented)
- [01 — Getting Started & Your First Vertical Slice](tutorials/01-getting-started.md): Offline setup, test suite walkthrough, and adding an end-to-end feature slice.

### How-To Guides (Task-Oriented)
- [Agent New Project Onboarding](how-to/agent-new-project-onboarding.md): Non-interactive initialization with `scripts/init_project.py --json`, auth/db decision tables, and common pitfalls.
- [External AWS, Identity, and GitHub Bootstrap](how-to/external-aws-and-github-bootstrap.md): One-time provisioning of `identity-service` client manifests, OIDC roles, SSM SecureStrings, `firstDeploy=true`, KeyValueStore sync, and branch protection.
- [Add a Vertical Slice](how-to/add-a-vertical-slice.md): Day-2 recipe for bounded contexts, Alembic migrations, authenticated routes, OpenAPI sync, React callers, and EventBridge cron jobs.
- [Local Development & Debugging](how-to/local-development-and-debugging.md): SQLite vs Postgres dev sandbox, offline `LocalIssuer` testing, WCAG 2.1 AA Playwright checks, and CI error resolution.

### Reference (Information-Oriented)
- [`init_project.py` & `dev.py` CLI Reference](reference/init-project-cli.md): Every CLI flag, identifier rule, `--json` output schema, and `--db none` pruning matrix.
- [Architecture & Runtime Contracts](reference/architecture-and-runtime-contracts.md): All `Settings` env vars, SSM precedence, HTTP/BFF endpoints, cookie names, CDK props/outputs, and CI workflows.
- [SpecOps CLI Reference](reference/cli.md): SpecOps PMaC commands.

### Explanation & Governance
- [Architecture & Polyrepo Model](explanation/architecture-and-polyrepo-model.md): Polyrepo boundaries, Cookie BFF + `viewerGate`, `NullPool` on Lambda, and automated SHA pinning.
- [Project Management as Code (PMaC)](explanation/project-management-as-code.md) · [Operating Manual](operating-manual.md) · [Contributing](contributing.md) · [ADR Registry](project/adrs/REGISTRY.md)
