# How-To: External AWS, Identity, and GitHub Bootstrap

Complete these one-time external provisioning steps in order after initializing a service repository from `project-template` (mirrors `init_project.py` `external_checklist`).

## 1. Register the OIDC Client in `srmccray/identity-service`

Copy `config/clients.<slug>.json` into `srmccray/identity-service` and deploy so `https://<domain>/api/v1/auth/callback` is an authorized redirect URI alongside local dev callbacks (`http://localhost:5173/api/v1/auth/callback` and `http://127.0.0.1:8100/api/v1/auth/callback`).

## 2. Bootstrap AWS & Deploy `<StackName>OidcRoles`

From `infra/` with administrative AWS credentials:

```bash
cd infra
npx cdk bootstrap
npx cdk deploy <StackName>OidcRoles
```

Capture the stack outputs for `AWS_DEPLOY_ROLE_ARN` and `AWS_PREFLIGHT_ROLE_ARN`.

## 3. Populate SSM `SecureString` Parameters

Create encrypted parameters under `/<slug>/prod/`:

| Parameter | Required when | Notes |
|---|---|---|
| `/<slug>/prod/BFF_STATE_SIGNING_KEY` | Always | 32+ cryptographically random bytes |
| `/<slug>/prod/OWNER_EMAILS` | `owner-private` or `public-with-owner` | Comma-separated lowercase email allowlist |
| `/<slug>/prod/DATABASE_URL` | `--db postgres` | Pooled async URL (e.g. Neon `-pooler` endpoint with `?sslmode=require`) |

For CI/CD Alembic migrations, configure direct unpooled Postgres credentials via `DATABASE_URL_UNPOOLED` in GitHub Secrets/Environment when running `deploy.yml`.

## 4. Run First Deploy (`firstDeploy=true`) & Sync `viewerGate` Keys

On a fresh stack the ECR repository is empty, so build the initial image from the local `Dockerfile` asset:

```bash
cd infra && npx cdk deploy <StackName> -c firstDeploy=true
```

If `--auth owner-private` is active, sync CloudFront KeyValueStore signing keys and copy `SITE_SESSION_KEYS` as needed:

```bash
uv run python -m identity_client.site_key_ops sync --kvs-arn <SiteKeyValueStoreArn>
```

## 5. Configure GitHub Variables, Secrets & Branch Protection

Set GitHub repository variables (`ENABLE_CDK_DEPLOY=true`, `ENABLE_SMOKE_CHECK=true`, optional `DOMAIN_NAME`, `HOSTED_ZONE_ID`, `ACM_CERTIFICATE_ARN`, `ALERT_EMAIL`) and secrets (`AWS_DEPLOY_ROLE_ARN`, `AWS_PREFLIGHT_ROLE_ARN`), enable GitHub Pages (`workflow` build), and apply branch protection:

```bash
uv run platform-ci branch-protection --apply
uv run platform-ci branch-protection --check
```
