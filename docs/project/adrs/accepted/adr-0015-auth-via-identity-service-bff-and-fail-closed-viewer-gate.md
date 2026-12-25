# ADR-0015: Authentication via `identity-service` Stateless Cookie BFF and Fail-Closed CloudFront `viewerGate`

## Status
Accepted

## Date
2026-12-25

## Context
`identity-service` (`https://auth.stephenmccray.com`) provides centralized OIDC + PKCE login and `identity-client` (`0.4.0`) provides the audited Stateless Cookie BFF (`BFFConfig`, `build_bff_router`, `create_bff_principal_dependency`), CloudFront `viewerGate` HS256 site-cookie helpers (`SiteKeyRing`, `ReloadingKeyRing`, `build_site_key_ring_source`), and `site_key_ops` CLI.

## Decision
1. Delegate authentication to `identity-service` via `identity-client` (`0.4.0`) rather than storing user credentials or duplicating BFF routes locally.
2. Default new services to **`owner-private`** (`AUTH_MODE=owner-private`): `OWNER_EMAILS` restricts access to configured owners, API routes require a verified session, and CloudFront `viewerGate` (`site_session`) blocks anonymous access to the S3-hosted SPA at the edge (`/api/v1/auth/resume`).
3. Support `public-with-owner` (public SPA/reads, owner-restricted mutations) and `multi-user` (any authenticated `identity-service` user, no edge gate) via `AUTH_MODE` and `scripts/init_project.py --auth`.

## Consequences
- Zero duplicated BFF or edge-cookie code in downstream services.
- New services fail closed (private) by default until explicitly configured otherwise.
