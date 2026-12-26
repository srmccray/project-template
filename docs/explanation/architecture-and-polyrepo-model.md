# Explanation: Architecture & Polyrepo Model

## 1. Why Four Coordinated Repositories

`srmccray/project-template` separates **application domain logic** from shared platform concerns so new services stay thin, auditable, and evergreen:
- **`platform-ci`** owns verification invariants, supply-chain scanning, branch protection helpers, ARM64 container build/Trivy gates, reusable deployment workflows, and automated first-party SHA bump workflows.
- **`@srmccray/platform-cdk`** owns battle-tested AWS CDK v2 constructs (`ServiceStack`, `GitHubOidcRoleStack`, CloudFront + S3 OAC, ARM64 container Lambda, HTTP API v2, CloudWatch monitoring).
- **`identity-service` (`identity-client`)** owns hosted OIDC/JWKS issuance and the extracted stateless Cookie BFF + CloudFront `viewerGate` SDK.
- **Each downstream service** owns its bounded contexts, migrations, UI features, SpecOps specifications (`docs/project/`), and environment secrets.

## 2. Fail-Closed Security Model

- **Edge `viewerGate` + BFF Cookies (`owner-private`)**: CloudFront evaluates a lightweight site cookie against keys synced to a CloudFront KeyValueStore before unauthenticated browsers ever reach static S3 assets or API origins; unauthorized page loads redirect cleanly to `/api/v1/auth/resume`.
- **Stateless Encrypted Session + CSRF**: Access/refresh tokens stay inside `HttpOnly` cookies paired with a readable `csrf_token` header (`X-CSRF-Token`) on unsafe requests. No bearer tokens live in `localStorage`.
- **Prod Fail-Closed Validation (`core/domain.py`)**: `Settings` refuses to boot with `ENVIRONMENT=local` inside Lambda/SSM, or in `ENVIRONMENT=prod` without `BFF_STATE_SIGNING_KEY`, `OWNER_EMAILS` (for restricted modes), and `SITE_SESSION_KEYS` (when `owner-private`).

## 3. Hexagonal Core & Serverless Database Lifecycle

- **`core` -> `composition`**: Pure validation rules (`domain.py`) never import SQLAlchemy, FastAPI, httpx, or boto3, enabling sub-second Hypothesis property testing and `mutmut` mutation gates (`>=80%`).
- **`NullPool` on Lambda & Postgres**: `core.database.Database` uses SQLAlchemy `NullPool` whenever running on AWS Lambda or PostgreSQL so connection pools never exhaust Serverless Postgres/Neon limits.

## 4. Evergreen Supply-Chain Automation

- Every GitHub Action, Docker base image, and first-party git dependency (`identity-client`, `platform-ci`, `@srmccray/platform-cdk`) is pinned to an immutable 40-char SHA or `@sha256:` digest.
- Upstream releases dispatch `bump-pins.yml` to open `platform-pins/*` PRs, while `update-pin-prs.yml` keeps auto-merge PRs rebased against strict `main` branch protection.
