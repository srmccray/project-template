# project-template

SpecOps serverless full-stack project template pre-wired with:
- **Auth & Edge Gate (`identity-service` `identity-client` `0.4.0`)**: Stateless encrypted cookie BFF (`/api/v1/auth/*`), `owner-private` / `public-with-owner` / `multi-user` authorization modes, and CloudFront KeyValueStore `viewerGate` support.
- **Infrastructure (`@srmccray/platform-cdk` `v0.3.0`)**: ARM64 Container Lambda (`lambda_handler.py`), HTTP API + CloudFront + S3 SPA edge routing, ECR, CloudWatch monitoring, and `GitHubOidcRoleStack`.
- **CI/CD & SpecOps (`platform-ci` `v0.5.0`)**: Invariants, supply-chain checks, PMaC graph enforcement, ARM64 container verification, Trivy, automated SHA pin bumps, AWS deploy, and GitHub Pages docs.

## Quickstart for New Services (Agents & Humans)

After creating a repository from `srmccray/project-template`:

```bash
uv sync --locked --dev
uv run python scripts/init_project.py \
  --name <kebab-slug> \
  --domain <fqdn> \
  --auth owner-private \
  --db postgres \
  --json
```

See [Agent New Project Onboarding](docs/how-to/agent-new-project-onboarding.md) and [CLI Reference](docs/reference/init-project-cli.md).

## Local Development

```bash
uv run python scripts/dev.py doctor --json
uv run python scripts/dev.py up
```
