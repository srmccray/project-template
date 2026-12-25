"""Executable pytest-bdd scenarios for US-0001."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient
from identity_client import SiteKeyRing
from identity_client.testing import LocalIssuer
from pytest_bdd import given, scenarios, then, when

from composition.app import create_app
from core.settings import Settings

scenarios("backend_chassis.feature")


@pytest.fixture
def bdd_ctx() -> dict[str, Any]:
    return {}


@given('the FastAPI app created by "create_app"')
def given_app(bdd_ctx: dict[str, Any], tmp_path: Path) -> None:
    issuer = LocalIssuer(issuer="https://auth.bdd.test", audience="project-template-web")
    cfg = Settings(
        environment="test",
        auth_mode="multi-user",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'bdd.db'}",
        identity_issuer=issuer.issuer,
        identity_client_id=issuer.audience,
        bff_state_signing_key="bdd-key",
        cookie_secure=False,
        _env_file=None,
    )
    bdd_ctx["client"] = TestClient(
        create_app(cfg, verifier=issuer.verifier(), identity_transport=issuer.mock_transport())
    )


@when('a client requests "GET /healthz" without "check_db=true" and with "check_db=true"')
def when_call_healthz(bdd_ctx: dict[str, Any]) -> None:
    cli: TestClient = bdd_ctx["client"]
    bdd_ctx["h_live"] = cli.get("/healthz")
    bdd_ctx["h_db"] = cli.get("/healthz?check_db=true")


@then(
    '"/healthz" returns 200 without querying the database and "/healthz?check_db=true" reports db="ok"'
)
def then_verify_healthz(bdd_ctx: dict[str, Any]) -> None:
    assert bdd_ctx["h_live"].status_code == 200
    assert "db" not in bdd_ctx["h_live"].json()
    assert bdd_ctx["h_db"].status_code == 200
    assert bdd_ctx["h_db"].json()["db"] == "ok"


@given(
    'an offline "LocalIssuer" and apps configured in "owner-private", "public-with-owner", and "multi-user" modes'
)
def given_mode_apps(bdd_ctx: dict[str, Any], tmp_path: Path) -> None:
    issuer = LocalIssuer(issuer="https://auth.bdd.test", audience="project-template-web")
    ring = SiteKeyRing.generate(datetime(2026, 12, 25, 12, 0, tzinfo=UTC))

    def _app(mode: str) -> TestClient:
        cfg = Settings(
            environment="test",
            auth_mode=mode,
            database_url=f"sqlite+aiosqlite:///{tmp_path / f'{mode}.db'}",
            identity_issuer=issuer.issuer,
            identity_client_id=issuer.audience,
            public_base_url="https://app.bdd.test",
            owner_emails="owner@bdd.test",
            bff_state_signing_key="bdd-key",
            cookie_secure=False,
            _env_file=None,
        )
        return TestClient(
            create_app(
                cfg,
                verifier=issuer.verifier(),
                identity_transport=issuer.mock_transport(),
                site_keys=(lambda: ring) if mode == "owner-private" else None,
            )
        )

    bdd_ctx["issuer"] = issuer
    bdd_ctx["priv"] = _app("owner-private")
    bdd_ctx["multi"] = _app("multi-user")


def _do_login(cli: TestClient, issuer: LocalIssuer, email: str) -> int:
    r = cli.get("/api/v1/auth/login", follow_redirects=False)
    qs = parse_qs(urlparse(r.headers["location"]).query)
    code = issuer.issue_authorization_code(
        client_id="project-template-web",
        redirect_uri="https://app.bdd.test/api/v1/auth/callback",
        code_challenge=qs["code_challenge"][0],
        email=email,
    )
    return cli.get(
        "/api/v1/auth/callback",
        params={"code": code, "state": qs["state"][0]},
        follow_redirects=False,
    ).status_code


@when('users complete OIDC PKCE login or call "/api/v1/session-info"')
def when_login_modes(bdd_ctx: dict[str, Any]) -> None:
    issuer: LocalIssuer = bdd_ctx["issuer"]
    bdd_ctx["priv_bad"] = _do_login(bdd_ctx["priv"], issuer, "other@bdd.test")
    bdd_ctx["priv_ok"] = _do_login(bdd_ctx["priv"], issuer, "owner@bdd.test")
    bdd_ctx["multi_ok"] = _do_login(bdd_ctx["multi"], issuer, "other@bdd.test")


@then('"owner-private" mints the edge site cookie and rejects non-owners with 403')
def then_priv_checks(bdd_ctx: dict[str, Any]) -> None:
    assert bdd_ctx["priv_bad"] == 403
    assert bdd_ctx["priv_ok"] == 302
    assert bdd_ctx["priv"].cookies.get("pt_site") is not None


@then('"multi-user" admits any valid authenticated principal without minting an edge site cookie')
def then_multi_checks(bdd_ctx: dict[str, Any]) -> None:
    assert bdd_ctx["multi_ok"] == 302
    assert bdd_ctx["multi"].cookies.get("pt_site") is None
    assert bdd_ctx["multi"].get("/api/v1/session-info").status_code == 200
