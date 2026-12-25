"""Blackbox frontdoor tests for FastAPI app, /healthz, and identity-client 0.4.0 BFF."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient
from identity_client import SiteKeyRing, verify_site_token
from identity_client.testing import LocalIssuer, TestPrincipal, create_test_principal_dependency

from composition.app import create_app
from composition.auth import mount_auth
from core.settings import Settings


def _make_settings(
    tmp_path: Path, *, auth_mode: str, owner_emails: str = "owner@example.test"
) -> Settings:
    return Settings(
        environment="test",
        auth_mode=auth_mode,
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
        identity_issuer="https://auth.example.test",
        identity_client_id="project-template-web",
        public_base_url="https://app.example.test",
        owner_emails=owner_emails,
        bff_state_signing_key="test-bff-state-key",
        cookie_secure=False,
        _env_file=None,
    )


def _login(client: TestClient, issuer: LocalIssuer, *, email: str, sub: str = "usr-1") -> int:
    login_resp = client.get("/api/v1/auth/login?return_to=/home", follow_redirects=False)
    assert login_resp.status_code == 302
    qs = parse_qs(urlparse(login_resp.headers["location"]).query)
    code = issuer.issue_authorization_code(
        client_id="project-template-web",
        redirect_uri="https://app.example.test/api/v1/auth/callback",
        code_challenge=qs["code_challenge"][0],
        sub=sub,
        email=email,
    )
    cb = client.get(
        "/api/v1/auth/callback",
        params={"code": code, "state": qs["state"][0]},
        follow_redirects=False,
    )
    return cb.status_code


def test_healthz_and_auth_modes(tmp_path: Path) -> None:
    issuer = LocalIssuer(issuer="https://auth.example.test", audience="project-template-web")
    ring = SiteKeyRing.generate(datetime(2026, 12, 25, 12, 0, tzinfo=UTC))

    # 1. owner-private: mints site cookie and blocks non-owner
    app_priv = create_app(
        _make_settings(tmp_path, auth_mode="owner-private"),
        verifier=issuer.verifier(),
        identity_transport=issuer.mock_transport(),
        site_keys=lambda: ring,
    )
    cli_priv = TestClient(app_priv)
    assert cli_priv.get("/healthz").json() == {
        "status": "ok",
        "version": "0.1.0",
        "environment": "test",
        "auth_mode": "owner-private",
        "database": "sqlite",
    }
    assert cli_priv.get("/healthz?check_db=true").json()["db"] == "ok"
    assert cli_priv.get("/api/v1/session-info").status_code == 401

    assert _login(cli_priv, issuer, email="stranger@example.test") == 403
    assert _login(cli_priv, issuer, email="owner@example.test") == 302
    site_cookie = cli_priv.cookies.get("pt_site")
    assert site_cookie is not None
    assert verify_site_token(site_cookie, ring, now_ts=int(datetime.now(UTC).timestamp())) is True
    info = cli_priv.get("/api/v1/session-info")
    assert info.status_code == 200
    assert info.json()["email"] == "owner@example.test"

    # 2. multi-user: admits any user and sets no edge site cookie
    app_multi = create_app(
        _make_settings(tmp_path, auth_mode="multi-user", owner_emails=""),
        verifier=issuer.verifier(),
        identity_transport=issuer.mock_transport(),
    )
    cli_multi = TestClient(app_multi)
    assert _login(cli_multi, issuer, email="anyone@example.test", sub="usr-2") == 302
    assert cli_multi.cookies.get("pt_site") is None
    assert cli_multi.get("/api/v1/session-info").json()["sub"] == "usr-2"

    # 3. TestPrincipal dependency override works cleanly
    _, dep = mount_auth(_make_settings(tmp_path, auth_mode="multi-user"), issuer.verifier())
    assert dep is not None
    override = create_test_principal_dependency(TestPrincipal(sub="usr-ovr"))
    assert override is not None
