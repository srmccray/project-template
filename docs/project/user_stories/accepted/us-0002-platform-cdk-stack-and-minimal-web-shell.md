---
id: '0002'
title: "Platform-CDK Serverless Stack and Minimal WCAG AA Web Shell"
status: Accepted
created: 2026-12-25
persona: "Devon"
target_bc: "infra"
feature: "FEAT-WEB-01"
governing_prd: "PRD-0001"
scenarios:
  - "ServiceStack synthesizes standard outputs with opt-in viewerGate and firstDeploy asset mode"
  - "Minimal web shell checks session state and exposes deterministic OpenAPI contract"
---

# US-0002 — Platform-CDK Serverless Stack and Minimal WCAG AA Web Shell

## Governing PRD
- [`PRD-0001: Evergreen Polyrepo Service Template & Agent Initializer`](../../product/accepted/prd-0001-evergreen-polyrepo-service-template-and-agent-initializer.md)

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
