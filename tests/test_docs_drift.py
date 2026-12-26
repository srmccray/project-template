"""Documentation drift gates verifying Settings, HTTP routes, agent files, and Diataxis build."""

from __future__ import annotations

from pathlib import Path

from fastapi.routing import APIRoute
from platform_ci.scaffold.docs_builder import build_static_site

from composition.app import create_app
from core.settings import Settings

ROOT = Path(__file__).resolve().parent.parent
CONTRACT_DOC = ROOT / "docs" / "reference" / "architecture-and-runtime-contracts.md"
IGNORED_BUILTIN_ROUTES = frozenset({"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"})


def test_settings_env_vars_documented_in_contracts() -> None:
    text = CONTRACT_DOC.read_text(encoding="utf-8")
    for field_name in Settings.model_fields:
        env_var = field_name.upper()
        assert f"`{env_var}`" in text, f"Missing Settings env var `{env_var}` in {CONTRACT_DOC}"


def test_http_routes_documented_in_contracts() -> None:
    text = CONTRACT_DOC.read_text(encoding="utf-8")
    app = create_app(Settings(app_version="0.0.0", environment="test", _env_file=None))  # type: ignore[call-arg]
    paths = sorted(
        route.path
        for route in app.routes
        if isinstance(route, APIRoute) and route.path not in IGNORED_BUILTIN_ROUTES
    )
    assert paths, "Expected at least one registered APIRoute"
    for route_path in paths:
        assert f"`{route_path}`" in text, f"Missing HTTP route `{route_path}` in {CONTRACT_DOC}"


def test_agent_and_diataxis_docs_under_line_limit(tmp_path: Path) -> None:
    for required in (
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        ".cursorrules",
        "README.md",
        "docs/index.md",
    ):
        assert (ROOT / required).is_file(), f"Missing {required}"

    docs_dir = ROOT / "docs"
    for md in sorted(docs_dir.rglob("*.md")):
        if md.is_relative_to(docs_dir / "project"):
            continue
        lines = len(md.read_text(encoding="utf-8").splitlines())
        assert lines < 400, f"{md.relative_to(ROOT)} is {lines} lines (>=400 warning threshold)"

    out_dir = tmp_path / "site"
    written = build_static_site(
        docs_dir,
        out_dir,
        base_url="/test/",
        site_title="test",
        openapi_file=ROOT / "web" / "openapi.json",
    )
    rel_written = {path.relative_to(out_dir).as_posix() for path in written}
    for quadrant in ("tutorials/", "how-to/", "reference/", "explanation/"):
        assert any(item.startswith(quadrant) and item.endswith(".html") for item in rel_written)
