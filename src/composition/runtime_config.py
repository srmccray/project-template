"""Process-cached Settings loader with AWS SSM Parameter Store overlay."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from core.settings import Settings
from core.ssm import load_ssm_parameters


def build_settings(*, ssm_client: Any = None, env_file: str | None = ".env") -> Settings:
    """Build ``Settings`` overlaying any decrypted SSM parameters when ``SSM_PARAMETER_PREFIX`` is set."""
    prefix = os.environ.get("SSM_PARAMETER_PREFIX", "").strip()
    if not prefix:
        return Settings(_env_file=env_file)  # type: ignore[call-arg]
    if ssm_client is None:
        import boto3

        ssm_client = boto3.client("ssm", region_name=os.environ.get("AWS_REGION", "us-east-1"))
    overlay: dict[str, Any] = {
        k.lower(): v for k, v in load_ssm_parameters(prefix, ssm_client).items()
    }
    return Settings(_env_file=env_file, **overlay)  # type: ignore[call-arg]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return process-cached ``Settings``."""
    return build_settings()
