---
id: '0004'
title: "Human and agent Diataxis documentation with automated drift gates"
status: Complete
completed: 2026-12-25
prs: ["#5"]
created: 2026-12-25
target_bc: scripts
allows_dependencies: true
dependencies:
  - TASK-0003
governing_adrs:
  - ADR-0001
  - ADR-0002
  - ADR-0006
  - ADR-0015
  - ADR-0018
governing_prds:
  - PRD-0002
governing_stories:
  - US-0004
---

# TASK-0004: Human and agent Diataxis documentation with automated drift gates

## Summary
Author full dual-audience (human developer/operator + AI coding agent) Diataxis documentation across `README.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, and `docs/{tutorials,how-to,reference,explanation}/`, propagate clean downstream docs via `scripts/init_project.py` (`init_docs_templates.py`), and enforce permanent parity through automated Settings, HTTP route, CLI flag, and static docs build drift tests.

## Acceptance Criteria
```gherkin
Scenario: Every runtime setting, HTTP route, and CLI flag is documented without drift
  Given the Settings model, FastAPI app routes, and CLI parsers
  When the documentation drift tests execute
  Then every Settings env var, HTTP route, and CLI flag appears in inline code in the reference docs and build-docs succeeds across all four Diataxis quadrants

Scenario: Initialized services inherit complete Diataxis and agent operating documentation
  Given a repository initialized via scripts/init_project.py
  When platform-ci invariants and pytest run inside the initialized copy
  Then README.md, docs/index.md, and all four Diataxis quadrants compile with zero broken links and pass all documentation drift checks
```

## Property Invariants
- Exhaustive set-inclusion drift checks over `Settings.model_fields`, `create_app().routes`, and CLI `ArgumentParser` options.

## Mutation Testing Scope
- None (documentation & downstream doc templates; `src/` unchanged).

## Definition of Done
1. `uv run spec-ops constitution check`, `uv run spec-ops health`, `uv run platform-ci invariants --all`, `uv run platform-ci supply-chain`, `uv run platform-ci specops-guard --check-graph`, `uv run pytest` (including `test_docs_drift.py`, `test_bdd_docs_drift.py`, and the 3-mode `init_project.py` matrix), and `uv run platform-ci build-docs` all pass with 0 errors and 0 warnings.
