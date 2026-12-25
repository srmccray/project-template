"""Immutable runtime configuration via env vars, .env, and SSM overlay."""

from __future__ import annotations

import os
import secrets

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from core.domain import (
    database_kind,
    parse_owner_emails,
    validate_auth_mode,
    validate_environment,
    validate_runtime_secrets,
)

DEFAULT_DATABASE_URL = "sqlite+aiosqlite:///./.local/app.db"
EPHEMERAL_STATE_KEY = secrets.token_urlsafe(32)


class Settings(BaseSettings):
    """Immutable application settings."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", frozen=True)

    app_version: str = "0.1.0"
    environment: str = "local"
    auth_mode: str = "owner-private"
    database_url: str = DEFAULT_DATABASE_URL
    ssm_parameter_prefix: str = ""
    aws_region: str = "us-east-1"

    identity_issuer: str = "http://127.0.0.1:8000"
    identity_client_id: str = "project-template-web"
    identity_idp_hint: str = "google"
    identity_jwks_url: str | None = None
    public_base_url: str = "http://localhost:5173"
    cookie_prefix: str = "pt"
    cookie_secure: bool = False
    site_cookie_name: str = "pt_site"
    bff_state_signing_key: str = Field(default="", repr=False)
    owner_emails: str = Field(default="", repr=False)
    site_session_keys: str = Field(default="", repr=False)

    @field_validator("environment")
    @classmethod
    def _known_environment(cls, value: str) -> str:
        return validate_environment(value)

    @field_validator("auth_mode")
    @classmethod
    def _known_auth_mode(cls, value: str) -> str:
        return validate_auth_mode(value)

    @model_validator(mode="after")
    def _runtime_secrets(self) -> Settings:
        validate_runtime_secrets(
            environment=self.environment,
            auth_mode=self.auth_mode,
            signing_key=self.bff_state_signing_key,
            owner_emails=self.owner_emails,
            ssm_prefix=self.ssm_parameter_prefix,
            on_lambda=bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME")),
            site_session_keys=self.site_session_keys,
        )
        return self

    @property
    def owners(self) -> frozenset[str]:
        return parse_owner_emails(self.owner_emails)

    @property
    def state_signing_key(self) -> str:
        return self.bff_state_signing_key or EPHEMERAL_STATE_KEY

    @property
    def secure_cookies(self) -> bool:
        return self.cookie_secure or self.environment == "prod"

    @property
    def database(self) -> str:
        return database_kind(self.database_url)
