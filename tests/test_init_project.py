"""Blackbox & property tests for scripts/init_project.py and scripts/dev.py."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from scripts import dev as dev_cli
from scripts import init_project
from scripts.init_transforms import (
    COOKIE_RE,
    SLUG_RE,
    STACK_RE,
    build_spec,
    derive_cookie_prefix,
    derive_stack_name,
    validate_slug,
)

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "cdk.out",
    "playwright-report",
    "test-results",
    ".local",
    "mutants",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}


def _copy_repo(dst: Path) -> None:
    def _ignore(directory: str, names: list[str]) -> set[str]:
        ignored = {n for n in names if n in EXCLUDE_DIRS or n.endswith(".tsbuildinfo")}
        if Path(directory).name == "dist" and Path(directory).parent.name == "api":
            ignored.update(names)
        return ignored

    shutil.copytree(ROOT, dst, ignore=_ignore, symlinks=True)


@given(st.from_regex(r"[a-z][a-z0-9]{1,8}(?:-[a-z0-9]{1,8}){0,3}", fullmatch=True))
def test_property_slug_and_derived_identifiers(slug: str) -> None:
    if slug == "project-template":
        return
    assert SLUG_RE.fullmatch(validate_slug(slug))
    assert STACK_RE.fullmatch(derive_stack_name(slug))
    assert COOKIE_RE.fullmatch(derive_cookie_prefix(slug))


def test_init_project_dry_run_preserves_files(tmp_path: Path) -> None:
    repo = tmp_path / "tpl"
    _copy_repo(repo)
    before_pyproject = (repo / "pyproject.toml").read_text(encoding="utf-8")

    proc = subprocess.run(
        [
            sys.executable,
            str(repo / "scripts" / "init_project.py"),
            "--root",
            str(repo),
            "--name",
            "habit-tracker",
            "--domain",
            "habits.example.com",
            "--dry-run",
            "--json",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload["dry_run"] is True
    assert payload["service_name"] == "habit-tracker"
    assert payload["stack_name"] == "HabitTrackerStack"
    assert payload["hosted_zone_name"] == "example.com"
    assert (repo / "pyproject.toml").read_text(encoding="utf-8") == before_pyproject
    assert (repo / "scripts" / "init_project.py").is_file()


@pytest.mark.parametrize(
    ("slug", "auth_mode", "db_mode", "domain"),
    [
        ("habit-tracker", "owner-private", "postgres", "habits.example.com"),
        ("public-notes", "public-with-owner", "postgres", ""),
        ("team-board", "multi-user", "none", "board.example.com"),
    ],
)
def test_init_project_matrix_passes_invariants_and_pytest(
    tmp_path: Path,
    slug: str,
    auth_mode: str,
    db_mode: str,
    domain: str,
) -> None:
    repo = tmp_path / slug
    _copy_repo(repo)

    cmd = [
        sys.executable,
        str(repo / "scripts" / "init_project.py"),
        "--root",
        str(repo),
        "--name",
        slug,
        "--auth",
        auth_mode,
        "--db",
        db_mode,
        "--skip-lock",
        "--json",
    ]
    if domain:
        cmd.extend(["--domain", domain])

    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    report = json.loads(proc.stdout)
    assert report["ok"] is True
    assert report["service_name"] == slug
    assert not (repo / "scripts" / "init_project.py").exists()
    assert not (repo / "scripts" / "init_transforms.py").exists()
    assert (repo / f"config/clients.{slug}.json").is_file()
    assert len(list((repo / "docs/project/adrs/accepted").glob("adr-*.md"))) >= 16
    assert not list((repo / "docs/project/backlog/refined").glob("*.md"))

    if db_mode == "none":
        assert not (repo / "src/core/database.py").exists()
        assert not (repo / "alembic.ini").exists()
        assert not (repo / "alembic").exists()
        src_text = "\n".join(p.read_text(encoding="utf-8") for p in (repo / "src").rglob("*.py"))
        assert "sqlalchemy" not in src_text
        assert "alembic" not in src_text

    env = dict(os.environ)
    env["PYTHONPATH"] = f"{repo / 'src'}:{repo}"
    for check_cmd in (
        [sys.executable, "-m", "platform_ci.cli.main", "invariants", "--all"],
        [sys.executable, "-m", "platform_ci.cli.main", "specops-guard", "--check-graph"],
        [sys.executable, "scripts/export_openapi.py", "--check"],
        [sys.executable, "-m", "pytest", "-q"],
    ):
        res = subprocess.run(
            check_cmd, cwd=repo, env=env, capture_output=True, text=True, check=False
        )
        assert res.returncode == 0, f"{check_cmd} failed:\n{res.stdout}\n{res.stderr}"


def test_build_spec_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        build_spec(name="project-template")
    with pytest.raises(ValueError):
        build_spec(name="Bad_Name")


def test_cli_flags_documented_in_reference() -> None:
    ref_text = (ROOT / "docs/reference/init-project-cli.md").read_text(encoding="utf-8")
    for action in init_project.build_parser()._actions:
        for opt in action.option_strings:
            if opt.startswith("--") and opt != "--help":
                assert f"`{opt}`" in ref_text, f"Undocumented init_project flag {opt}"
    sub_action = next(a for a in dev_cli.build_parser()._actions if getattr(a, "choices", None))
    for subparser in sub_action.choices.values():  # type: ignore[union-attr]
        for action in subparser._actions:
            for opt in action.option_strings:
                if opt.startswith("--") and opt != "--help":
                    assert f"`{opt}`" in ref_text, f"Undocumented dev.py flag {opt}"
