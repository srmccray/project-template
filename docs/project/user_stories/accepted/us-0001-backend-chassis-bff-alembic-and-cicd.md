---
id: '0001'
title: "Backend Chassis, Identity BFF, Alembic, and CI/CD Workflows"
status: Accepted
created: 2026-12-25
persona: "Priya"
target_bc: "composition"
feature: "FEAT-CORE-01"
governing_prd: "PRD-0001"
scenarios:
  - "Health probe reports readiness without waking the DB unless check_db=true"
  - "Stateless Cookie BFF enforces owner-private, public-with-owner, and multi-user modes"
---

# US-0001 — Backend Chassis, Identity BFF, Alembic, and CI/CD Workflows

## Governing PRD
- [`PRD-0001: Evergreen Polyrepo Service Template & Agent Initializer`](../../product/accepted/prd-0001-evergreen-polyrepo-service-template-and-agent-initializer.md)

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
