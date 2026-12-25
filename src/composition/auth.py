"""Stateless Cookie BFF and edge viewerGate wiring via identity-client 0.4.0."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter
from identity_client import (
    BFFConfig,
    IdentityClientConfig,
    JWKSClient,
    JWTVerifier,
    KeyRingSource,
    build_bff_router,
    build_site_key_ring_source,
    create_bff_principal_dependency,
)
from identity_client.bff import PrincipalDep

from core.domain import OWNER_RESTRICTED_MODES
from core.settings import Settings


def build_verifier(
    settings: Settings,
    transport: httpx.AsyncBaseTransport | None = None,
) -> JWTVerifier:
    """Build an offline EdDSA JWKS verifier for ``identity-service``."""
    cfg = IdentityClientConfig(
        issuer=settings.identity_issuer,
        audience=settings.identity_client_id,
        jwks_url=settings.identity_jwks_url,
    )
    return JWTVerifier(cfg, jwks_client=JWKSClient(cfg, transport=transport))


def build_bff_config(settings: Settings) -> BFFConfig:
    """Translate ``Settings`` into an ``identity_client.BFFConfig``."""
    owner_emails = settings.owners if settings.auth_mode in OWNER_RESTRICTED_MODES else None
    site_cookie_name = settings.site_cookie_name if settings.auth_mode == "owner-private" else None
    return BFFConfig(
        issuer=settings.identity_issuer,
        client_id=settings.identity_client_id,
        public_base_url=settings.public_base_url,
        state_signing_key=settings.state_signing_key,
        cookie_prefix=settings.cookie_prefix,
        idp_hint=settings.identity_idp_hint or None,
        cookie_secure=settings.secure_cookies,
        owner_emails=owner_emails,
        site_cookie_name=site_cookie_name,
    )


def mount_auth(
    settings: Settings,
    verifier: JWTVerifier,
    *,
    site_keys: KeyRingSource | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> tuple[APIRouter, PrincipalDep]:
    """Build the BFF router and matching principal dependency."""
    bff_cfg = build_bff_config(settings)
    principal_dep = create_bff_principal_dependency(bff_cfg, verifier)
    resolved_keys = site_keys
    if bff_cfg.site_cookie_name and resolved_keys is None:
        resolved_keys = build_site_key_ring_source(
            raw_keys=settings.site_session_keys,
            ssm_parameter_prefix=settings.ssm_parameter_prefix,
            aws_region=settings.aws_region,
        )
    router = build_bff_router(
        bff_cfg,
        verifier,
        principal_dep=principal_dep,
        site_key_ring=resolved_keys,
        transport=transport,
        clock=clock,
    )
    return router, principal_dep
