# ADR-0018: Tagged First-Party Releases and Auto-Merged Pin Bumps

## Status
Accepted

## Date
2026-12-25

## Context
First-party providers (`platform-ci`, `platform-cdk`, and `identity-service` `identity-client`) are already CI-gated before release. Waiting 7 days or creating manual tasks to bump their 40-char SHAs causes template and service drift.

## Decision
1. Wire `.github/workflows/bump-pins.yml` (`reusable-bump-pins.yml`) and `.github/workflows/update-pin-prs.yml` (`reusable-update-pin-prs.yml`) with `[tool.platform_ci.specops_guard] first_party_owners = ["srmccray"]`.
2. Non-major first-party pin-bump PRs (`platform-pins/*`) auto-merge once all required CI and `pr-aws-preflight` checks pass; major bumps wait for human review.
3. Third-party dependencies retain `open-pull-requests-limit: 0`, the `>= 7 day` release-age cooldown, and human-reviewed updates.

## Consequences
- `project-template` and services initialized from it stay continuously current with upstream fixes without manual SHA edits.
