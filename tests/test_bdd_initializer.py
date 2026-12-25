"""Executable pytest-bdd scenarios for US-0003."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when

from tests.test_init_project import _copy_repo

ROOT = Path(__file__).resolve().parent.parent

scenarios("initializer_dx.feature")


@pytest.fixture
def dx_ctx() -> dict[str, Any]:
    return {}


@given("a fresh copy of the template repository")
def given_fresh_copy(dx_ctx: dict[str, Any], tmp_path: Path) -> None:
    repo = tmp_path / "copied"
    _copy_repo(repo)
    dx_ctx["repo"] = repo


@when(
    'an agent runs "scripts/init_project.py --name habit-tracker --auth owner-private --db postgres --json" or "--auth multi-user --db none --json"'
)
def when_run_initializer(dx_ctx: dict[str, Any]) -> None:
    repo: Path = dx_ctx["repo"]
    proc = subprocess.run(
        [
            sys.executable,
            str(repo / "scripts/init_project.py"),
            "--root",
            str(repo),
            "--name",
            "habit-tracker",
            "--auth",
            "owner-private",
            "--db",
            "postgres",
            "--skip-lock",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    dx_ctx["report"] = json.loads(proc.stdout)


@then(
    "service names, stacks, OIDC manifests, and PMaC registries are updated cleanly with foundational ADRs preserved"
)
def then_pmac_and_ids_updated(dx_ctx: dict[str, Any]) -> None:
    repo: Path = dx_ctx["repo"]
    assert dx_ctx["report"]["service_name"] == "habit-tracker"
    assert (repo / "config/clients.habit-tracker.json").is_file()
    assert len(list((repo / "docs/project/adrs/accepted").glob("adr-*.md"))) >= 16
    assert not (repo / "scripts/init_project.py").exists()


@then(
    'the initialized repository passes "platform-ci invariants --all", "specops-guard --check-graph", "export_openapi.py --check", and "pytest"'
)
def then_checks_pass(dx_ctx: dict[str, Any]) -> None:
    repo: Path = dx_ctx["repo"]
    env = dict(os.environ)
    env["PYTHONPATH"] = f"{repo / 'src'}:{repo}"
    for cmd in (
        [sys.executable, "-m", "platform_ci.cli.main", "invariants", "--all"],
        [sys.executable, "-m", "platform_ci.cli.main", "specops-guard", "--check-graph"],
        [sys.executable, "scripts/export_openapi.py", "--check"],
        [sys.executable, "-m", "pytest", "-q"],
    ):
        subprocess.run(cmd, cwd=repo, env=env, check=True)


@given('the repository scripts under "scripts/"')
def given_scripts_dir() -> None:
    assert (ROOT / "scripts/dev.py").is_file()


@when('a developer runs "scripts/dev.py doctor --json"')
def when_run_doctor(dx_ctx: dict[str, Any]) -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/dev.py"), "doctor", "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    dx_ctx["doctor"] = json.loads(proc.stdout)


@then("structured JSON readiness checks for Python, Node, and Docker are printed")
def then_doctor_json(dx_ctx: dict[str, Any]) -> None:
    checks = dx_ctx["doctor"]["checks"]
    assert {"python", "uv", "node", "npm", "docker"} <= set(checks.keys())
    assert dx_ctx["doctor"]["ok"] is True
