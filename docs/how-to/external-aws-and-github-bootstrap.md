# How-To: External AWS, Identity, and GitHub Bootstrap

After initializing your repository, complete these external provisioning steps once per service:

## 1. Register OIDC Client in `srmccray/identity-service`

Copy the generated `config/clients.<slug>.json` manifest into `srmccray/identity-service` and deploy so `https://<domain>/api/v1/auth/callback` is an authorized redirect URI.

## 2. Bootstrap AWS OIDC Roles & SSM Parameters

Deploy `<StackName>OidcRoles` once with bootstrap AWS credentials:

```bash
cd infra && npx cdk deploy <StackName>OidcRoles
```

Populate SSM SecureStrings under `/<slug>/prod/`:
- `BFF_STATE_SIGNING_KEY` (32+ random bytes)
- `OWNER_EMAILS` (for `owner-private` or `public-with-owner`)
- `DATABASE_URL` (for `--db postgres`, e.g., Neon / Lakebase Postgres URL)

## 3. First Deploy & CloudFront KeyValueStore Sync

Run the first CDK deploy with `firstDeploy=true`, then (if `owner-private`) sync edge cookie signing keys:

```bash
cd infra && npx cdk deploy <StackName> -c firstDeploy=true
uv run python -m identity_client.site_key_ops sync --kvs-arn <SiteKeyValueStoreArn>
```

## 4. GitHub Repository Settings & Branch Protection

Set GitHub repository variables (`ENABLE_CDK_DEPLOY=true`, `ENABLE_SMOKE_CHECK=true`, optional `DOMAIN_NAME`) and secrets (`AWS_DEPLOY_ROLE_ARN`, `AWS_PREFLIGHT_ROLE_ARN`), then apply branch protection:

```bash
uv run platform-ci branch-protection --apply
uv run platform-ci branch-protection --check
```
