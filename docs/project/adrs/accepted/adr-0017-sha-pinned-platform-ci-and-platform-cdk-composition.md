# ADR-0017: SHA-Pinned `platform-ci` Workflows and `@srmccray/platform-cdk` Serverless Stack Composition

## Status
Accepted

## Date
2026-12-25

## Context
`srmccray/platform-ci` and `srmccray/platform-cdk` encapsulate shared CI/CD reusable workflows, supply-chain/SpecOps gates, and AWS CDK L3 serverless constructs (CloudFront + S3 OAC + HTTP API v2 + ARM64 container Lambda + ECR + CloudWatch alarms + GitHub OIDC deploy roles).

## Decision
1. Install `platform-ci` strictly in `[dependency-groups] dev` pinned by 40-char commit SHA so Lambda runtime exports stay minimal.
2. Compose `infra/` exclusively from SHA-pinned `@srmccray/platform-cdk` (`infra/.npmrc` `ignore-scripts=true`), using default construct IDs (no legacy `ids` overrides) and `GitHubOidcRoleStack` + `firstDeploy` asset fallback.
3. Pin every GitHub Action to a 40-char SHA, every Docker image to an `@sha256:` digest, and keep Dependabot auto-PRs disabled (`open-pull-requests-limit: 0`) with a `>= 7 day` cooldown for third-party updates.

## Consequences
- No duplicated CI scripts or CDK constructs; `platform-ci aws-preflight --fail-on-replacement` guards every infra PR.
