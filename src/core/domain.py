"""Pure core domain rules (ADR-0013, ADR-0014, ADR-0015). Zero infrastructure imports."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ENVIRONMENTS = frozenset({"local", "test", "prod"})
AUTH_MODES = frozenset({"owner-private", "public-with-owner", "multi-user"})
OWNER_RESTRICTED_MODES = frozenset({"owner-private", "public-with-owner"})

ASYNC_POSTGRES = "postgresql+asyncpg"
POSTGRES_SCHEMES = frozenset({"postgres", "postgresql", "postgresql+asyncpg", "postgresql+psycopg"})
LIBPQ_ONLY = frozenset({"sslmode", "channel_binding", "options", "target_session_attrs"})
SSL_MODES = frozenset({"disable", "allow", "prefer", "require", "verify-ca", "verify-full"})


def parse_owner_emails(raw: str) -> frozenset[str]:
    """Normalize a comma-separated owner email allowlist into lowercase addresses."""
    return frozenset(part.strip().lower() for part in raw.split(",") if part.strip())


def validate_environment(value: str) -> str:
    """Return ``value`` if it is a known deployment tier, else raise ``ValueError``."""
    if value not in ENVIRONMENTS:
        raise ValueError(f"environment must be one of {sorted(ENVIRONMENTS)}")
    return value


def validate_auth_mode(value: str) -> str:
    """Return ``value`` if it is a supported auth posture, else raise ``ValueError``."""
    if value not in AUTH_MODES:
        raise ValueError(f"auth_mode must be one of {sorted(AUTH_MODES)}")
    return value


def database_kind(url: str) -> str:
    """Classify a SQLAlchemy URL as ``sqlite``, ``postgres``, ``none``, or ``unknown``."""
    cleaned = url.strip()
    if not cleaned:
        return "none"
    scheme = cleaned.partition(":")[0].partition("+")[0].lower()
    if scheme == "sqlite":
        return "sqlite"
    if scheme in {"postgres", "postgresql"}:
        return "postgres"
    return "unknown"


def to_async_url(url: str) -> str:
    """Normalize libpq Postgres URLs for ``asyncpg``; non-Postgres URLs pass through."""
    parts = urlsplit(url.strip())
    if parts.scheme not in POSTGRES_SCHEMES:
        return url.strip()
    query = parse_qsl(parts.query, keep_blank_values=True)
    sslmode = dict(query).get("sslmode")
    kept = [(key, value) for key, value in query if key not in LIBPQ_ONLY]
    if sslmode in SSL_MODES and not any(key == "ssl" for key, _ in kept):
        kept.append(("ssl", sslmode))
    return urlunsplit((ASYNC_POSTGRES, parts.netloc, parts.path, urlencode(kept), parts.fragment))


def validate_runtime_secrets(
    *,
    environment: str,
    auth_mode: str,
    signing_key: str,
    owner_emails: str,
    ssm_prefix: str,
    on_lambda: bool,
    site_session_keys: str = "",
) -> None:
    """Fail closed: prod requires real secrets per auth_mode, and local never runs on AWS."""
    if environment == "local" and (on_lambda or ssm_prefix.strip()):
        raise ValueError("ENVIRONMENT=local is forbidden inside AWS Lambda or with SSM active")
    if environment == "prod":
        if not signing_key.strip():
            raise ValueError("BFF_STATE_SIGNING_KEY is required in prod")
        if auth_mode in OWNER_RESTRICTED_MODES and not parse_owner_emails(owner_emails):
            raise ValueError("OWNER_EMAILS is required in prod for owner-restricted auth modes")
        if auth_mode == "owner-private" and not site_session_keys.strip():
            raise ValueError("SITE_SESSION_KEYS is required in prod when auth_mode=owner-private")
