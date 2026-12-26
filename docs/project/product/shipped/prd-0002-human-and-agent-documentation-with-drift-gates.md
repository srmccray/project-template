---
id: '0002'
title: Human and Agent Diataxis Documentation with Drift Gates
status: Shipped
created: 2026-12-25
shipped_date: 2026-12-25
target_persona: Nina, Priya, Devon
component: docs
---

# PRD-0002 — Human and Agent Diataxis Documentation with Drift Gates

## Who this is for

- **Nina (Autonomous Coding Agent / New-Service Operator)**: Needs crisp agent entry points (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`), an unambiguous playbook for `scripts/init_project.py --json`, day-2 vertical slice instructions, and machine-verified runtime contracts so she never guesses env vars, cookie names, or CI gates.
- **Priya & Devon (Backend & Infrastructure Engineers)**: Need 4-quadrant Diataxis documentation (`tutorials/`, `how-to/`, `reference/`, `explanation/`), Mermaid topology diagrams, and automated drift gates ensuring docs never lag behind Settings, HTTP routes, or CLI flags.

## What good looks like

1. **Dual-Audience Frontdoors**: `README.md`, `docs/index.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, and `docs/operating-manual.md` give both human developers and AI agents immediate orientation, invariants, and exact preflight commands, with `spec-ops constitution check` passing cleanly.
2. **Complete Diataxis Quadrants**:
   - **Tutorial**: Offline local setup and first vertical slice (`docs/tutorials/01-getting-started.md`).
   - **How-To**: Agent onboarding, external AWS/identity/GitHub bootstrap, adding vertical slices, and local dev/troubleshooting (`docs/how-to/*`), with stale `bootstrap-project.md` removed.
   - **Reference**: CLI flags (`init-project-cli.md`) and runtime/HTTP/CDK contracts (`architecture-and-runtime-contracts.md`).
   - **Explanation**: Polyrepo topology, Cookie BFF + `viewerGate` security, and evergreen SHA pinning (`architecture-and-polyrepo-model.md`).
3. **Downstream Propagation & Drift Gates (`US-0004`)**: Initialized services inherit tailored `README.md`, `docs/index.md`, adapted agent constitutions, and automated drift tests (`test_docs_drift.py`, `test_bdd_docs_drift.py`) verifying every `Settings` env var, HTTP route, and CLI flag stays documented.

## Linked User Stories

- [`US-0004`: Human and Agent Diataxis Docs and Automated Drift Gates](../../user_stories/accepted/us-0004-human-and-agent-diataxis-docs-and-drift-gates.md)

## Implementing Backlog Tasks

- [`TASK-0004`: Human and agent Diataxis documentation with automated drift gates](../../backlog/complete/0004-human-and-agent-diataxis-documentation-and-drift-gates.md)
