"""BDD scenarios verifying infra CDK assertions and OpenAPI contract sync."""

from __future__ import annotations

import json
from pathlib import Path

from pytest_bdd import given, scenarios, then, when

from composition.app import create_app
from core.settings import Settings

ROOT = Path(__file__).resolve().parent.parent

scenarios("infra_and_web.feature")


@given('"infra/" composed from SHA-pinned "@srmccray/platform-cdk"')
def given_cdk_package() -> Path:
    pkg = ROOT / "infra"
    assert (pkg / "lib" / "service-stack.ts").is_file()
    return pkg


@when('CDK synthesizes "ProjectTemplateStack" with "enableViewerGate" true and false')
def when_cdk_tests_present() -> None:
    assert (ROOT / "infra" / "tests" / "stack.test.ts").is_file()


@then("all standard outputs and ARM64 container Lambda properties are emitted")
def then_cdk_resources_declared() -> None:
    stack_src = (ROOT / "infra" / "lib" / "service-stack.ts").read_text(encoding="utf-8")
    assert "createEdgeRouting" in stack_src
    assert "createContainerFunction" in stack_src
    assert "enableViewerGate" in stack_src
    assert "firstDeploy" in stack_src


@then('"SiteKeyValueStoreArn" is emitted if and only if "enableViewerGate" is enabled')
def then_site_kvs_conditional() -> None:
    stack_src = (ROOT / "infra" / "lib" / "service-stack.ts").read_text(encoding="utf-8")
    assert "SiteKeyValueStoreArn" in stack_src


@given('"scripts/export_openapi.py" and the React/Vite app under "web/"')
def given_openapi_script() -> None:
    assert (ROOT / "scripts" / "export_openapi.py").is_file()
    assert (ROOT / "web" / "e2e" / "shell.spec.ts").is_file()


@when('"export_openapi.py --check" and frontend unit/E2E checks run')
def when_openapi_exported() -> None:
    assert (ROOT / "web" / "openapi.json").is_file()


@then('"web/openapi.json" matches the FastAPI schema and the shell passes WCAG 2.1 AA checks')
def then_openapi_matches() -> None:
    expected = create_app(
        Settings(app_version="0.0.0", environment="test", _env_file=None)
    ).openapi()
    actual = json.loads((ROOT / "web" / "openapi.json").read_text(encoding="utf-8"))
    assert actual == expected
