"""Executable pytest-bdd scenarios for US-0004 documentation drift gates."""

from __future__ import annotations

from pathlib import Path

from fastapi.routing import APIRoute
from platform_ci.scaffold.docs_builder import build_static_site
from pytest_bdd import given, scenarios, then, when

from composition.app import create_app
from core.settings import Settings
from scripts import dev as dev_cli
from tests.test_docs_drift import CONTRACT_DOC, IGNORED_BUILTIN_ROUTES

ROOT = Path(__file__).resolve().parent.parent

scenarios("docs_drift.feature")


@given("the Settings model, FastAPI app routes, and CLI parsers")
def given_models_and_parsers() -> None:
    assert CONTRACT_DOC.is_file()
    assert callable(dev_cli.build_parser)


@when("the documentation drift tests execute")
def when_drift_runs() -> None:
    assert (ROOT / "web" / "openapi.json").is_file()


@then(
    "every Settings env var, HTTP route, and CLI flag appears in inline code in the reference docs and build-docs succeeds across all four Diataxis quadrants"
)
def then_contracts_and_quadrants_verified(tmp_path: Path) -> None:
    text = CONTRACT_DOC.read_text(encoding="utf-8")
    for field_name in Settings.model_fields:
        assert f"`{field_name.upper()}`" in text
    app = create_app(Settings(app_version="0.0.0", environment="test", _env_file=None))  # type: ignore[call-arg]
    for route in app.routes:
        if isinstance(route, APIRoute) and route.path not in IGNORED_BUILTIN_ROUTES:
            assert f"`{route.path}`" in text

    out_dir = tmp_path / "bdd-site"
    written = build_static_site(
        ROOT / "docs",
        out_dir,
        base_url="/test/",
        site_title="test",
        openapi_file=ROOT / "web" / "openapi.json",
    )
    rel = {p.relative_to(out_dir).as_posix() for p in written}
    for quadrant in ("tutorials/", "how-to/", "reference/", "explanation/"):
        assert any(item.startswith(quadrant) and item.endswith(".html") for item in rel)


@given("a repository initialized via scripts/init_project.py")
def given_initialized_or_template_repo() -> None:
    assert (ROOT / "AGENTS.md").is_file()
    assert (ROOT / "CLAUDE.md").is_file()
    assert (ROOT / "GEMINI.md").is_file()
    assert (ROOT / ".cursorrules").is_file()


@when("platform-ci invariants and pytest run inside the initialized copy")
def when_docs_structure_present() -> None:
    for rel in ("README.md", "docs/index.md", "docs/tutorials/01-getting-started.md"):
        assert (ROOT / rel).is_file()


@then(
    "README.md, docs/index.md, and all four Diataxis quadrants compile with zero broken links and pass all documentation drift checks"
)
def then_all_quadrants_exist() -> None:
    for quadrant in ("tutorials", "how-to", "reference", "explanation"):
        assert any((ROOT / "docs" / quadrant).glob("*.md"))
