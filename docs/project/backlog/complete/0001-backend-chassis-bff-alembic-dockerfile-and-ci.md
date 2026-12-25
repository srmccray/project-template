---
id: '0001'
title: "Backend chassis, identity-client BFF, Alembic, Dockerfile, and platform-ci workflows"
status: Complete
completed: 2026-12-25
prs: ["#2"]
created: 2026-12-25
target_bc: composition
allows_dependencies: true
dependencies: []
governing_adrs:
  - ADR-0013
  - ADR-0014
  - ADR-0015
  - ADR-0017
  - ADR-0018
governing_prds:
  - PRD-0001
governing_stories:
  - US-0001
---

# TASK-0001: Backend chassis, `identity-client` BFF, Alembic, `Dockerfile`, and `platform-ci` workflows

## Summary
Establish the Python 3.13 / `uv` workspace, hexagonal `core` + `composition` bounded contexts, `identity-client` `0.4.0` BFF integration (`owner-private`, `public-with-owner`, `multi-user`), Alembic baseline, ARM64 Lambda `Dockerfile`, and SHA-pinned `platform-ci` `v0.5.0` workflows.

## Acceptance Criteria
```gherkin
Scenario: Health probe reports readiness without waking the DB unless check_db=true
  Given the FastAPI app created by "create_app"
  When a client requests "GET /healthz" without "check_db=true" and with "check_db=true"
  Then "/healthz" returns 200 without querying the database and "/healthz?check_db=true" reports db="ok"

Scenario: Stateless Cookie BFF enforces owner-private, public-with-owner, and multi-user modes
  Given an offline "LocalIssuer" and apps configured in "owner-private", "public-with-owner", and "multi-user" modes
  When users complete OIDC PKCE login or call "/api/v1/session-info"
  Then "owner-private" mints the edge site cookie and rejects non-owners with 403
  And "multi-user" admits any valid authenticated principal without minting an edge site cookie
```

## Property Invariants
- `to_async_url`: normalizes Neon `postgres://`/`postgresql://` URLs to `postgresql+asyncpg://` and translates `sslmode` -> `ssl` while passing non-Postgres URLs through unchanged.
- `validate_runtime_secrets`: fails closed when `local` runs on Lambda/SSM or when `prod` lacks required secrets for the active `auth_mode`.

## Mutation Testing Scope
- `src/core/domain.py` (>=80% kill score under `mutmut`).

## Definition of Done
1. `uv lock --check`, `ruff`, `mypy`, `pytest`, `mutmut` (>=80%), and `platform-ci` invariants/supply-chain/graph gates pass.
