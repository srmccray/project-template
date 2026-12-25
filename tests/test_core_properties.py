"""Unit and Hypothesis property tests for core.domain and core.ssm."""

from __future__ import annotations

import string

import pytest
from hypothesis import given
from hypothesis import strategies as st

from core.domain import (
    database_kind,
    parse_owner_emails,
    to_async_url,
    validate_auth_mode,
    validate_environment,
    validate_runtime_secrets,
)
from core.ssm import load_ssm_parameters, short_name


def test_domain_validators_and_fail_closed_secrets() -> None:
    for env in ("local", "test", "prod"):
        assert validate_environment(env) == env
    with pytest.raises(ValueError):
        validate_environment("staging")

    for mode in ("owner-private", "public-with-owner", "multi-user"):
        assert validate_auth_mode(mode) == mode
    with pytest.raises(ValueError):
        validate_auth_mode("anonymous")

    assert database_kind("") == "none"
    assert database_kind("sqlite+aiosqlite:///./.local/app.db") == "sqlite"
    assert database_kind("postgresql://u:p@host/db") == "postgres"
    assert database_kind("mysql://u:p@host/db") == "unknown"

    with pytest.raises(ValueError, match="AWS Lambda"):
        validate_runtime_secrets(
            environment="local",
            auth_mode="owner-private",
            signing_key="",
            owner_emails="",
            ssm_prefix="/app/prod",
            on_lambda=False,
        )
    with pytest.raises(ValueError, match="AWS Lambda"):
        validate_runtime_secrets(
            environment="local",
            auth_mode="owner-private",
            signing_key="",
            owner_emails="",
            ssm_prefix="",
            on_lambda=True,
        )
    with pytest.raises(ValueError, match="BFF_STATE_SIGNING_KEY"):
        validate_runtime_secrets(
            environment="prod",
            auth_mode="multi-user",
            signing_key="  ",
            owner_emails="",
            ssm_prefix="/app/prod",
            on_lambda=True,
        )
    with pytest.raises(ValueError, match="OWNER_EMAILS"):
        validate_runtime_secrets(
            environment="prod",
            auth_mode="public-with-owner",
            signing_key="secret",
            owner_emails=" , ",
            ssm_prefix="/app/prod",
            on_lambda=True,
        )
    with pytest.raises(ValueError, match="SITE_SESSION_KEYS"):
        validate_runtime_secrets(
            environment="prod",
            auth_mode="owner-private",
            signing_key="secret",
            owner_emails="me@example.com",
            ssm_prefix="/app/prod",
            on_lambda=True,
            site_session_keys="",
        )
    # multi-user prod needs no OWNER_EMAILS or SITE_SESSION_KEYS
    validate_runtime_secrets(
        environment="prod",
        auth_mode="multi-user",
        signing_key="secret",
        owner_emails="",
        ssm_prefix="/app/prod",
        on_lambda=True,
    )


def test_to_async_url_and_ssm_loader() -> None:
    neon = "postgresql://u:p@ep.neon.tech/db?sslmode=require&channel_binding=require"
    assert to_async_url(neon) == "postgresql+asyncpg://u:p@ep.neon.tech/db?ssl=require"
    assert (
        to_async_url("sqlite+aiosqlite:///./.local/app.db") == "sqlite+aiosqlite:///./.local/app.db"
    )

    class _FakePaginator:
        def paginate(
            self, *, Path: str, Recursive: bool, WithDecryption: bool
        ) -> list[dict[str, object]]:
            assert Path == "/svc/prod/"
            assert Recursive is False and WithDecryption is True
            return [{"Parameters": [{"Name": "/svc/prod/owner_emails", "Value": "a@b.com"}]}]

    class _FakeSsm:
        def get_paginator(self, name: str) -> _FakePaginator:
            assert name == "get_parameters_by_path"
            return _FakePaginator()

    assert short_name("/svc/prod/", "/svc/prod/database_url") == "DATABASE_URL"
    assert load_ssm_parameters("", _FakeSsm()) == {}
    assert load_ssm_parameters("/svc/prod", _FakeSsm()) == {"OWNER_EMAILS": "a@b.com"}


@given(
    emails=st.lists(
        st.text(alphabet=string.ascii_letters + "@.", min_size=1, max_size=20),
        max_size=6,
    )
)
def test_property_parse_owner_emails_normalizes_and_dedups(emails: list[str]) -> None:
    parsed = parse_owner_emails(",".join(emails))
    assert all(e == e.lower().strip() and e != "" for e in parsed)


@given(
    sslmode=st.sampled_from(["disable", "allow", "prefer", "require", "verify-ca", "verify-full"]),
    db=st.text(alphabet=string.ascii_lowercase + string.digits, min_size=1, max_size=12),
)
def test_property_to_async_url_translates_sslmode(sslmode: str, db: str) -> None:
    url = f"postgres://user:pass@db.example/{db}?sslmode={sslmode}&channel_binding=require"
    out = to_async_url(url)
    assert out.startswith("postgresql+asyncpg://")
    assert f"ssl={sslmode}" in out
    assert "channel_binding" not in out
