# ADR-0013: Python 3.13, `uv`, FastAPI, Async SQLAlchemy 2, and Alembic Backend Stack

## Status
Accepted

## Date
2026-12-25

## Context
Services in the `srmccray` polyrepo run on ARM64 Python 3.13 AWS Lambda container images backed by PostgreSQL (Neon serverless Postgres in production, SQLite or local Postgres 16 in development). Reusing one backend stack keeps CI workflows, `Dockerfile` patterns, and agent tooling uniform.

## Decision
1. Python 3.13 managed exclusively via `uv` (`uv sync --locked`, `uv run ...`).
2. FastAPI composition root with RFC 7807 `application/problem+json` error responses and Pydantic v2 DTOs.
3. Async SQLAlchemy 2.0 (`NullPool` on AWS Lambda), Neon `libpq` -> `asyncpg` URL normalization (`to_async_url`), and Alembic migrations executed by `reusable-deploy-serverless.yml` (unless the service opts out via `--db none`).
4. Runtime secrets in production are overlaid from AWS SSM Parameter Store (`SSM_PARAMETER_PREFIX`); `ENVIRONMENT=local` fails closed if Lambda or SSM is active.

## Consequences
- Shared patterns, container builds, and database smoke checks work identically across services.
- Services without relational state can drop SQLAlchemy/Alembic cleanly via `scripts/init_project.py --db none`.
