"""AWS Lambda entrypoint via Mangum (with documented seam for scheduled jobs)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from mangum import Mangum

from composition.app import create_app
from composition.runtime_config import get_settings

settings = get_settings()
app = create_app(settings)
http_handler = Mangum(app, lifespan="off")


def handler(event: dict[str, Any], context: Any) -> Mapping[str, Any]:
    """Handle API Gateway HTTP events (extend here for EventBridge scheduled jobs)."""
    return http_handler(event, context)
