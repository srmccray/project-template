"""Non-interactive project initializer for repos created from srmccray/project-template.

Usage:
  uv run python scripts/init_project.py --name <kebab-slug> [--domain <fqdn>] \
    [--auth owner-private|public-with-owner|multi-user] [--db postgres|none] \
    [--skip-lock] [--dry-run] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from init_docs_templates import (  # noqa: E402
    render_service_docs_index,
    render_service_readme,
)
from init_transforms import (  # noqa: E402
    APP_NO_DB,
    AUTH_CHOICES,
    DB_CHOICES,
    InitSpec,
    build_external_checklist,
    build_spec,
    prune_feature_and_bdd_db,
    prune_pyproject_db,
    replace_identifiers,
    rewrite_ci_workflow,
    rewrite_clients_manifest,
    rewrite_deploy_workflow,
)

TEXT_REWRITE_PATHS = (
    "pyproject.toml",
    "specops.toml",
    "src/core/settings.py",
    "src/composition/app.py",
    ".env.example",
    "infra/package.json",
    "infra/package-lock.json",
    "infra/bin/app.ts",
    "infra/lib/service-stack.ts",
    "infra/tests/stack.test.ts",
    "web/package.json",
    "web/package-lock.json",
    "web/index.html",
    "web/openapi.json",
    "web/src/App.tsx",
    "web/src/App.test.tsx",
    "web/e2e/shell.spec.ts",
    "tests/test_app_and_auth.py",
    "tests/test_bdd_backend.py",
    ".github/workflows/canary.yml",
    ".github/workflows/deploy-pages.yml",
    ".github/workflows/mutation.yml",
    ".github/workflows/dependency-audit.yml",
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".cursorrules",
    "docs/operating-manual.md",
    "docs/contributing.md",
    "docs/tutorials/01-getting-started.md",
    "docs/how-to/add-a-vertical-slice.md",
    "docs/how-to/local-development-and-debugging.md",
    "docs/how-to/external-aws-and-github-bootstrap.md",
    "docs/reference/architecture-and-runtime-contracts.md",
    "docs/explanation/architecture-and-polyrepo-model.md",
)

SELF_CLEANUP_FILES = (
    "scripts/init_project.py",
    "scripts/init_transforms.py",
    "scripts/init_docs_templates.py",
    "tests/test_init_project.py",
    "tests/test_bdd_initializer.py",
    "tests/features/initializer_dx.feature",
    "docs/how-to/agent-new-project-onboarding.md",
    "docs/reference/init-project-cli.md",
)

DB_PRUNE_PATHS = (
    "alembic.ini",
    "alembic",
    "scripts/migrate.py",
    "src/core/database.py",
    "compose.dev.yml",
)

RESET_PMAC_DIRS = (
    "docs/project/product/idea",
    "docs/project/product/shaped",
    "docs/project/product/accepted",
    "docs/project/product/shipped",
    "docs/project/user_stories/accepted",
    "docs/project/backlog/proposed",
    "docs/project/backlog/refined",
    "docs/project/backlog/complete",
)


def _rewrite_file(path: Path, fn: object, *, dry_run: bool, updated: list[str], root: Path) -> None:
    if not path.is_file():
        return
    original = path.read_text(encoding="utf-8")
    transformed = fn(original)  # type: ignore[operator]
    if transformed != original:
        updated.append(path.relative_to(root).as_posix())
        if not dry_run:
            path.write_text(transformed, encoding="utf-8")


def _reset_pmac(
    root: Path, spec: InitSpec, *, dry_run: bool, updated: list[str], removed: list[str]
) -> None:
    for rel in RESET_PMAC_DIRS:
        target = root / rel
        if not target.is_dir():
            continue
        for md in sorted(target.glob("*.md")):
            removed.append(md.relative_to(root).as_posix())
            if not dry_run:
                md.unlink()
    replacements = {
        "docs/project/user_stories/PERSONAS.md": (
            f"# {spec.title} Personas\n\n"
            "## 1. Owner — Service Operator & Primary User\n"
            f"- **Role**: Operates and accesses `{spec.slug}`.\n\n"
            "## 2. Developer — Feature & Platform Engineer\n"
            f"- **Role**: Implements and verifies `{spec.slug}` changes.\n"
        ),
        "docs/project/product/REGISTRY.md": "# PRD Registry\n\n| ID | Title | Status |\n|---|---|---|\n",
        "docs/project/user_stories/REGISTRY.md": "# User Story Registry\n\n| ID | Title | Status |\n|---|---|---|\n",
        "docs/project/backlog/PRIORITY.md": "# Backlog Priority Index\n\nStrict sequential order of execution.\n",
        "docs/project/backlog/ROADMAP.md": "# Delivery Roadmap\n\nAdd milestones when shaping PRDs.\n",
        "README.md": render_service_readme(spec),
        "docs/index.md": render_service_docs_index(spec),
    }
    for rel, content in replacements.items():
        path = root / rel
        updated.append(rel)
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")


def _apply_db_none(
    root: Path, spec: InitSpec, *, dry_run: bool, updated: list[str], removed: list[str]
) -> None:
    for rel in DB_PRUNE_PATHS:
        target = root / rel
        if not target.exists():
            continue
        removed.append(rel)
        if not dry_run:
            shutil.rmtree(target) if target.is_dir() else target.unlink()

    settings_path = root / "src/core/settings.py"
    _rewrite_file(
        settings_path,
        lambda s: s.replace(
            'DEFAULT_DATABASE_URL = "sqlite+aiosqlite:///./.local/app.db"',
            'DEFAULT_DATABASE_URL = ""',
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / ".env.example",
        lambda s: s.replace(
            "DATABASE_URL=sqlite+aiosqlite:///./.local/app.db\n", "DATABASE_URL=\n"
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    app_path = root / "src/composition/app.py"
    updated.append("src/composition/app.py")
    if not dry_run:
        app_path.write_text(APP_NO_DB.replace("__SLUG__", spec.slug), encoding="utf-8")

    # Remove check_db tests and regenerate web/openapi.json without db query parameter.
    _rewrite_file(
        root / "tests/test_app_and_auth.py",
        lambda s: (
            s.replace('"database": "sqlite",', '"database": "none",')
            .replace('    assert cli_priv.get("/healthz?check_db=true").json()["db"] == "ok"\n', "")
            .replace("database_url=f\"sqlite+aiosqlite:///{tmp_path / 'test.db'}\",\n        ", "")
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / "tests/features/backend_chassis.feature",
        lambda s: prune_feature_and_bdd_db(s, "")[0],
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / "tests/test_bdd_backend.py",
        lambda s: prune_feature_and_bdd_db("", s)[1],
        dry_run=dry_run,
        updated=updated,
        root=root,
    )


def initialize_repository(
    root: Path, spec: InitSpec, *, dry_run: bool = False, skip_lock: bool = False
) -> dict[str, object]:
    """Apply all identifier, auth, database, PMaC, and cleanup transforms to ``root``."""
    updated: list[str] = []
    removed: list[str] = []

    for rel in TEXT_REWRITE_PATHS:
        _rewrite_file(
            root / rel,
            lambda s: replace_identifiers(s, spec),
            dry_run=dry_run,
            updated=updated,
            root=root,
        )

    _rewrite_file(
        root / "src/core/settings.py",
        lambda s: s.replace(
            'auth_mode: str = "owner-private"', f'auth_mode: str = "{spec.auth_mode}"'
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / ".env.example",
        lambda s: s.replace("AUTH_MODE=owner-private", f"AUTH_MODE={spec.auth_mode}"),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / "infra/lib/service-stack.ts",
        lambda s: s.replace(
            "const enableViewerGate = props.enableViewerGate ?? true;",
            f"const enableViewerGate = props.enableViewerGate ?? {'true' if spec.auth_mode == 'owner-private' else 'false'};",
        ).replace(
            'AUTH_MODE: enableViewerGate ? "owner-private" : "multi-user",',
            f'AUTH_MODE: enableViewerGate ? "owner-private" : "{spec.auth_mode if spec.auth_mode != "owner-private" else "multi-user"}",',
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    if spec.auth_mode != "owner-private":
        _rewrite_file(
            root / "infra/tests/stack.test.ts",
            lambda s: s.replace(
                "  const template = synth({\n    domainName:",
                "  const template = synth({\n    enableViewerGate: true,\n    domainName:",
            ),
            dry_run=dry_run,
            updated=updated,
            root=root,
        )

    _rewrite_file(
        root / ".github/workflows/ci.yml",
        lambda s: rewrite_ci_workflow(s, spec),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _rewrite_file(
        root / ".github/workflows/deploy.yml",
        lambda s: rewrite_deploy_workflow(s, spec),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    if spec.db_mode == "none":
        _rewrite_file(
            root / "pyproject.toml", prune_pyproject_db, dry_run=dry_run, updated=updated, root=root
        )
        _apply_db_none(root, spec, dry_run=dry_run, updated=updated, removed=removed)
        if not dry_run and not skip_lock:
            subprocess.run(["uv", "lock"], cwd=root, check=True)

    # Replace config/clients.project-template.json -> config/clients.<slug>.json
    old_client = root / "config/clients.project-template.json"
    new_client = root / f"config/clients.{spec.slug}.json"
    if old_client.is_file():
        removed.append("config/clients.project-template.json")
        if not dry_run:
            old_client.unlink()
    updated.append(f"config/clients.{spec.slug}.json")
    if not dry_run:
        new_client.parent.mkdir(parents=True, exist_ok=True)
        new_client.write_text(rewrite_clients_manifest(spec), encoding="utf-8")

    # Trim custom invariant #4 from AGENTS.md and remove self-setup scripts/tests.
    _rewrite_file(
        root / "AGENTS.md",
        lambda s: re.sub(
            r"4\. \*\*Initializing a New Service.*?(?=5\. \*\*Adding Scheduled Jobs)",
            "",
            s,
            flags=re.DOTALL,
        ),
        dry_run=dry_run,
        updated=updated,
        root=root,
    )
    _reset_pmac(root, spec, dry_run=dry_run, updated=updated, removed=removed)

    if not dry_run and (root / "scripts" / "export_openapi.py").is_file():
        subprocess.run(
            [sys.executable, str(root / "scripts" / "export_openapi.py")],
            cwd=root,
            capture_output=True,
            check=True,
        )
        updated.append("web/openapi.json")

    for rel in SELF_CLEANUP_FILES:
        target = root / rel
        if target.exists():
            removed.append(rel)
            if not dry_run:
                target.unlink()

    return {
        "ok": True,
        "dry_run": dry_run,
        "service_name": spec.slug,
        "stack_name": spec.stack_name,
        "auth_mode": spec.auth_mode,
        "db_mode": spec.db_mode,
        "domain": spec.domain or None,
        "hosted_zone_name": spec.hosted_zone_name or None,
        "updated_files": sorted(set(updated)),
        "removed_paths": sorted(set(removed)),
        "external_checklist": build_external_checklist(spec),
    }


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for scripts/init_project.py."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Service slug (kebab-case)")
    parser.add_argument("--stack-name", default=None, help="CloudFormation stack prefix")
    parser.add_argument("--cookie-prefix", default=None, help="Session cookie prefix")
    parser.add_argument("--domain", default="", help="Optional custom FQDN")
    parser.add_argument("--hosted-zone-name", default=None, help="Optional Route53 apex zone")
    parser.add_argument("--github-owner", default="srmccray", help="GitHub org/user owner")
    parser.add_argument("--auth", choices=AUTH_CHOICES, default="owner-private")
    parser.add_argument("--db", choices=DB_CHOICES, default="postgres")
    parser.add_argument("--root", default=None, help="Target repo root (default: parent dir)")
    parser.add_argument("--skip-lock", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    spec = build_spec(
        name=args.name,
        stack_name=args.stack_name,
        cookie_prefix=args.cookie_prefix,
        domain=args.domain,
        hosted_zone_name=args.hosted_zone_name,
        github_owner=args.github_owner,
        auth_mode=args.auth,
        db_mode=args.db,
    )
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    report = initialize_repository(root, spec, dry_run=args.dry_run, skip_lock=args.skip_lock)
    if args.json:
        sys.stdout.write(json.dumps(report, indent=2) + "\n")
    else:
        sys.stdout.write(f"Initialized {spec.slug} ({spec.auth_mode}, db={spec.db_mode})\n")
        for item in report["external_checklist"]:  # type: ignore[attr-defined]
            sys.stdout.write(f"  {item}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
