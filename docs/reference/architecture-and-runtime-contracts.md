# Reference: Architecture, Runtime, HTTP, & CDK Contracts

## 1. Runtime Settings (`core.settings.Settings`)

Resolution order in `composition.runtime_config.get_settings()`:
`os.environ` > AWS SSM Parameter Store (`SSM_PARAMETER_PREFIX` in prod/Lambda) > `.env` > Pydantic defaults.

| Env Var | Default | Description & Prod Rules |
|---|---|---|
| `APP_VERSION` | `"0.1.0"` | Reported by `/healthz` and FastAPI OpenAPI metadata. |
| `ENVIRONMENT` | `"local"` | One of `local`, `test`, `prod`. `ENVIRONMENT=local` is forbidden on Lambda or with SSM active. |
| `AUTH_MODE` | `"owner-private"` | One of `owner-private`, `public-with-owner`, `multi-user`. |
| `DATABASE_URL` | `"sqlite+aiosqlite:///./.local/app.db"` *(or `""` if `--db none`)* | Normalized to `postgresql+asyncpg` (`ssl=` mapped from `sslmode=`). |
| `SSM_PARAMETER_PREFIX` | `""` | SSM path prefix loaded recursively when running outside `local`/`test`. |
| `AWS_REGION` | `"us-east-1"` | AWS region for SSM and CloudFront KVS operations. |
| `IDENTITY_ISSUER` | `"http://127.0.0.1:8000"` | OIDC issuer URL (prod CDK sets `https://auth.stephenmccray.com`). |
| `IDENTITY_CLIENT_ID` | `"project-template-web"` | OIDC client audience registered in `identity-service`. |
| `IDENTITY_IDP_HINT` | `"google"` | Upstream identity provider hint passed on `/api/v1/auth/login`. |
| `IDENTITY_JWKS_URL` | `None` | Optional explicit JWKS URL override. |
| `PUBLIC_BASE_URL` | `"http://localhost:5173"` | External origin used for OIDC callback URI construction. |
| `COOKIE_PREFIX` | `"pt"` | Cookie namespace (`<prefix>_access`, `<prefix>_refresh`). |
| `COOKIE_SECURE` | `False` | Forced `True` whenever `ENVIRONMENT=prod`. |
| `SITE_COOKIE_NAME` | `"pt_site"` | Edge `viewerGate` cookie name (active when `AUTH_MODE=owner-private`). |
| `BFF_STATE_SIGNING_KEY` | `""` *(secret)* | Required non-empty in `ENVIRONMENT=prod`. |
| `OWNER_EMAILS` | `""` *(secret)* | Comma-separated allowlist; required in `prod` for `owner-private` and `public-with-owner`. |
| `SITE_SESSION_KEYS` | `""` *(secret)* | Required in `prod` when `AUTH_MODE=owner-private` (unless CloudFront KVS keys injected). |

---

## 2. HTTP & Identity BFF Endpoints

Mounted by `src/composition/app.py` (`create_app`) and `identity_client.build_bff_router`:

| Method & Path | Auth | Purpose |
|---|---|---|
| `GET` `/healthz` | Public | Liveness probe (`status`, `version`, `environment`, `auth_mode`, `database`); `?check_db=true` runs `SELECT 1` when DB is enabled. |
| `GET` `/api/v1/session-info` | `require_user` | Returns `sub`, `email`, `auth_mode`, `roles`, `ws_id`, and `perms` for the verified principal. |
| `GET` `/api/v1/auth/login` | Public | Initiates OIDC PKCE authorization redirect with signed state cookie. |
| `GET` `/api/v1/auth/callback` | Public | Exchanges OIDC authorization code, enforces `OWNER_EMAILS`, sets encrypted cookies + `csrf_token` + optional `SITE_COOKIE_NAME`. |
| `POST` `/api/v1/auth/refresh` | `csrf_token` | Single-flight refresh token rotation via `X-CSRF-Token`. |
| `POST` `/api/v1/auth/logout` | `csrf_token` | Clears BFF session and optional edge site cookies. |
| `GET` `/api/v1/auth/me` | Cookie session | Returns `401`/`403` JSON or active `UserSession` consumed by `SessionGate.tsx`. |
| `GET` `/api/v1/auth/resume` | Public | Edge `viewerGate` sign-in redirect entrypoint preserving `return_to`. |

Errors return RFC 9457 `application/problem+json` via `core.problems.register_problem_handlers`.

---

## 3. CDK Stack, Outputs & GitHub Workflows

`infra/lib/service-stack.ts` composes `@srmccray/platform-cdk` constructs:
- **`ServiceStackProps`**: `stage` (`prod`), `ssmParameterPrefix`, optional `domainName`, `hostedZoneName`, `hostedZoneId`, `certificateArn`, `alertEmail`, `firstDeploy`, `enableViewerGate` (`true` for `owner-private`).
- **Standard CloudFormation Outputs**: `SiteBucketName`, `DistributionId`, `LambdaFunctionName`, `EcrRepositoryUri`, `CloudFrontUrl`, `HttpApiEndpoint`, plus `DomainUrl` (when `domainName` is set) and `SiteKeyValueStoreArn` (when `enableViewerGate` is enabled).
- **`GitHubOidcRoleStack`**: Separate OIDC deploy & preflight role stack in `infra/bin/app.ts` for stage `prod`.
- **GitHub Workflows (`.github/workflows/`)**: `ci.yml`, `deploy.yml`, `deploy-pages.yml`, `canary.yml`, `mutation.yml`, `dependency-audit.yml`, `bump-pins.yml`, and `update-pin-prs.yml`.
