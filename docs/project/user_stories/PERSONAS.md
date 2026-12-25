# User Personas

---

## 1. Nina — The New-System Prototyper & Autonomous Agent
- **Role**: Engineer or coding agent spinning up a new `srmccray` serverless service from `project-template`.
- **Goals**: One non-interactive `--json` command (`scripts/init_project.py`) that wires auth, DB, infra, web, and SpecOps cleanly.

---

## 2. Priya — The Full-Stack Service Architect
- **Role**: Engineer building domain features on FastAPI, `identity-client` `0.4.0` BFF, Neon Postgres/Alembic, and React/Vite.
- **Goals**: Hexagonal bounded contexts, OpenAPI-generated TypeScript types, and WCAG 2.1 AA compliance from day one.

---

## 3. Devon — The Serverless Platform & Security Operator
- **Role**: Platform operator running `@srmccray/platform-cdk` stacks on AWS with `pr-aws-preflight`, ARM64 container Lambdas, and auto-merged `srmccray/*` pin bumps.
- **Goals**: Fail-closed (`owner-private` + `viewerGate`) defaults, immutable pinning, and automated pin updates.
