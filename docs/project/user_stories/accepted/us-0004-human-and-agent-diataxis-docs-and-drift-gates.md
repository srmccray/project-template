---
id: '0004'
title: "Human and Agent Diataxis Docs and Automated Drift Gates"
status: Accepted
created: 2026-12-25
persona: "Nina"
target_bc: "scripts"
feature: "FEAT-DOCS-01"
governing_prd: "PRD-0002"
scenarios:
  - "Every runtime setting, HTTP route, and CLI flag is documented without drift"
  - "Initialized services inherit complete Diataxis and agent operating documentation"
---

# US-0004 — Human and Agent Diataxis Docs and Automated Drift Gates

## Governing PRD
- [`PRD-0002: Human and Agent Diataxis Documentation with Drift Gates`](../../product/accepted/prd-0002-human-and-agent-documentation-with-drift-gates.md)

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
