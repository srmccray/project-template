---
id: '0003'
title: "Agent-native init_project.py, dev.py local DX, and Diataxis docs"
status: Complete
completed: 2026-12-25
prs: ["#2"]
created: 2026-12-25
target_bc: scripts
allows_dependencies: false
dependencies:
  - TASK-0001
  - TASK-0002
governing_adrs:
  - ADR-0013
  - ADR-0015
  - ADR-0017
  - ADR-0018
governing_prds:
  - PRD-0001
governing_stories:
  - US-0003
---

# TASK-0003: Agent-native `init_project.py`, `dev.py` local DX, and Diataxis docs

## Summary
Deliver `scripts/init_project.py` (non-interactive `--json` initializer tested across `--auth` and `--db` modes in CI), `scripts/dev.py` (`doctor`, `up`) + `compose.dev.yml`, and complete Diataxis documentation (`README.md`, `docs/index.md`, `docs/how-to/*`, `docs/reference/*`).

## Acceptance Criteria
```gherkin
Scenario: init_project.py rewrites identifiers, resets PMaC state, and passes invariants across auth/db modes
  Given a fresh copy of the template repository
  When an agent runs "scripts/init_project.py --name habit-tracker --auth owner-private --db postgres --json" or "--auth multi-user --db none --json"
  Then service names, stacks, OIDC manifests, and PMaC registries are updated cleanly with foundational ADRs preserved
  And the initialized repository passes "platform-ci invariants --all", "specops-guard --check-graph", "export_openapi.py --check", and "pytest"

Scenario: dev.py doctor reports local toolchain readiness in JSON
  Given the repository scripts under "scripts/"
  When a developer runs "scripts/dev.py doctor --json"
  Then structured JSON readiness checks for Python, Node, and Docker are printed
```

## Property Invariants
- Slug & PascalCase identifier derivation preserves valid Python/NPM/CFN naming constraints.

## Mutation Testing Scope
- None (`scripts/`).

## Definition of Done
1. Matrix tests for `init_project.py` pass across `(owner-private, postgres)`, `(public-with-owner, postgres)`, and `(multi-user, none)`; `dev.py doctor --json` and `platform-ci build-docs` pass.
