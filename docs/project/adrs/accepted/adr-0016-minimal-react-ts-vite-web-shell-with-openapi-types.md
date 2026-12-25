# ADR-0016: Minimal React 18, Strict TypeScript & Vite Web Shell with Generated OpenAPI Types

## Status
Accepted

## Date
2026-12-25

## Context
Downstream web apps share a low-supply-chain-risk frontend toolchain: React 18, strict TypeScript, Vite, zero external CDN scripts, semantic CSS custom properties (`web/src/styles/`), OpenAPI-generated TypeScript types, Vitest unit tests, and Playwright + `@axe-core/playwright` WCAG 2.1 AA accessibility checks.

## Decision
1. Pin all `web/package.json` dependencies exactly with `web/.npmrc` (`ignore-scripts=true`, `save-exact=true`).
2. Keep the template `web/` surface minimal: semantic light/dark CSS tokens (`tokens.css`, `shell.css`), `SessionGate.tsx`, `api/session.ts` (CSRF + single-flight `/refresh`), `api/client.ts` consuming `openapi-typescript` output (`web/src/api/dist/schema.generated.ts`), and `scripts/export_openapi.py --check` in CI.
3. Enforce WCAG 2.1 A/AA in light and dark modes via `web/e2e/shell.spec.ts`.

## Consequences
- Zero speculative UI components to delete when starting a new project, while every build, lint, OpenAPI drift, and accessibility gate works on day one.
