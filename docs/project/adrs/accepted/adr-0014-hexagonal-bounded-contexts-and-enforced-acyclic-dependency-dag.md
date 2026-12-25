# ADR-0014: Hexagonal Bounded Contexts and Enforced Acyclic Dependency DAG

## Status
Accepted

## Date
2026-12-25

## Context
Large services rot when business rules import web frameworks, ORMs, or AWS SDKs directly, or when bounded contexts form circular dependencies.

## Decision
1. Organize Python code under `src/` into explicit bounded contexts (`core`, new domain contexts, and `composition` at the top).
2. Keep pure domain modules (`src/<bc>/domain.py`) free of forbidden infrastructure imports (`fastapi`, `starlette`, `sqlalchemy`, `httpx`, `boto3`, `identity_client`, `alembic`), enforced by `platform-ci invariants --all`.
3. Declare `bc_names` and `allowed_bc_deps` in `[tool.platform_ci.invariants]` in `pyproject.toml` so CI rejects any cross-context dependency cycle.

## Consequences
- Pure domain modules stay fast to unit-test, property-test with Hypothesis, and mutation-test with `mutmut`.
- Wiring lives strictly in `src/composition/`.
