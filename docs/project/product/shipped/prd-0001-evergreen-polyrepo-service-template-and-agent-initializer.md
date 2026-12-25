---
id: '0001'
title: Evergreen Polyrepo Service Template & Agent Initializer
status: Shipped
created: 2026-12-25
shipped_date: 2026-12-25
target_persona: Nina, Priya, Devon
component: core
---

# PRD-0001 — Evergreen Polyrepo Service Template & Agent Initializer

## Who this is for

- **Nina (New-System Prototyper / Autonomous Agent)**: Needs a ready-to-clone GitHub Template Repository that initializes cleanly via one non-interactive `--json` command (`scripts/init_project.py`) and leaves `docs/project/` ready for the new service's first domain PRD.
- **Priya & Devon**: Need `project-template` to run the full production stack in CI (FastAPI + `identity-client` `0.4.0` Cookie BFF + Alembic/Postgres 16 + ARM64 Lambda `Dockerfile` + React/Vite + `openapi-typescript` + Playwright/axe + `@srmccray/platform-cdk` `v0.3.0`) and stay evergreen via `platform-pins/*` auto-merges.

## What good looks like

1. **Backend & CI Chassis (`US-0001`)**: Hexagonal `core` + `composition` bounded contexts, `identity-client` `0.4.0` BFF supporting `owner-private`, `public-with-owner`, and `multi-user`, Alembic baseline + Postgres 16 CI gate, multi-stage ARM64 `Dockerfile`, and full `platform-ci` `v0.5.0` workflows.
2. **CDK Infra & Minimal Web Shell (`US-0002`)**: `@srmccray/platform-cdk` `v0.3.0` stack (`enableViewerGate`, `firstDeploy`, `GitHubOidcRoleStack`), deterministic `web/openapi.json` export, and minimal accessible React/Vite shell tested with Vitest + Playwright/axe.
3. **Agent Initializer & Local DX (`US-0003`)**: Non-interactive `scripts/init_project.py` (tested in CI across `--auth` and `--db` combinations) plus `scripts/dev.py` (`doctor`, `up`) and Diataxis documentation.

## Linked User Stories

- [`US-0001`: Backend Chassis, Identity BFF, Alembic, and CI/CD Workflows](../../user_stories/accepted/us-0001-backend-chassis-bff-alembic-and-cicd.md)
- [`US-0002`: Platform-CDK Serverless Stack and Minimal WCAG AA Web Shell](../../user_stories/accepted/us-0002-platform-cdk-stack-and-minimal-web-shell.md)
- [`US-0003`: Non-Interactive Agent Initializer and Local Developer Sandbox](../../user_stories/accepted/us-0003-agent-initializer-and-local-developer-dx.md)

## Implementing Backlog Tasks

- [`TASK-0001`: Backend chassis, identity-client BFF, Alembic, Dockerfile, and platform-ci workflows](../../backlog/complete/0001-backend-chassis-bff-alembic-dockerfile-and-ci.md)
- [`TASK-0002`: Platform-CDK stack and minimal WCAG AA React/Vite web shell](../../backlog/complete/0002-platform-cdk-stack-and-minimal-web-shell.md)
- [`TASK-0003`: Agent-native init_project.py, dev.py local DX, and Diataxis docs](../../backlog/complete/0003-agent-initializer-dev-dx-and-diataxis-docs.md)
