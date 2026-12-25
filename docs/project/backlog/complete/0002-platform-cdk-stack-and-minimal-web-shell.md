---
id: '0002'
title: "Platform-CDK stack and minimal WCAG AA React/Vite web shell"
status: Complete
completed: 2026-12-25
prs: ["#2"]
created: 2026-12-25
target_bc: infra
allows_dependencies: true
dependencies:
  - TASK-0001
governing_adrs:
  - ADR-0015
  - ADR-0016
  - ADR-0017
governing_prds:
  - PRD-0001
governing_stories:
  - US-0002
---

# TASK-0002: Platform-CDK stack and minimal WCAG AA React/Vite web shell

## Summary
Add `infra/` composed from SHA-pinned `@srmccray/platform-cdk` `v0.3.0` (`ProjectTemplateStack` + `ProjectTemplateStackOidcRoles`, `enableViewerGate`, `firstDeploy`, `node:test` assertions), `scripts/export_openapi.py`, and the minimal React 18 + strict TS + Vite `web/` shell with semantic CSS tokens, BFF session handling, Vitest, and Playwright + `@axe-core/playwright` WCAG AA tests.

## Acceptance Criteria
```gherkin
Scenario: ServiceStack synthesizes standard outputs with opt-in viewerGate and firstDeploy asset mode
  Given "infra/" composed from SHA-pinned "@srmccray/platform-cdk"
  When CDK synthesizes "ProjectTemplateStack" with "enableViewerGate" true and false
  Then all standard outputs and ARM64 container Lambda properties are emitted
  And "SiteKeyValueStoreArn" is emitted if and only if "enableViewerGate" is enabled

Scenario: Minimal web shell checks session state and exposes deterministic OpenAPI contract
  Given "scripts/export_openapi.py" and the React/Vite app under "web/"
  When "export_openapi.py --check" and frontend unit/E2E checks run
  Then "web/openapi.json" matches the FastAPI schema and the shell passes WCAG 2.1 AA checks
```

## Property Invariants
- Covered by TypeScript `Template.fromStack` assertions, OpenAPI determinism check, and WCAG 2.1 AA axe scans.

## Mutation Testing Scope
- None (TypeScript/React/CDK).

## Definition of Done
1. `npm --prefix infra test` and `cdk synth` pass; `npm --prefix web` lint, typecheck, Vitest, build, and Playwright/axe E2E pass; `export_openapi.py --check` passes.
