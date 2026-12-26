"""Local developer sandbox CLI: doctor & up (API + Vite + optional Postgres).

Usage:
  uv run python scripts/dev.py doctor [--json] [--require-docker]
  uv run python scripts/dev.py up [--no-db] [--api-port 8100] [--web-port 5173]
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from dev_checks import inspect_toolchain  # noqa: E402

ROOT = SCRIPT_DIR.parent


def _cmd_doctor(args: argparse.Namespace) -> int:
    report = inspect_toolchain(require_docker=bool(args.require_docker))
    if args.json:
        sys.stdout.write(json.dumps(report, indent=2) + "\n")
    else:
        checks = report["checks"]
        assert isinstance(checks, dict)
        for name, info in checks.items():
            mark = "OK" if info["available"] else ("FAIL" if info["required"] else "SKIP")
            sys.stdout.write(f"[{mark}] {name}: {info.get('version') or 'missing'}\n")
    return 0 if report["ok"] else 1


def _cmd_up(args: argparse.Namespace) -> int:
    compose = ROOT / "compose.dev.yml"
    if not args.no_db and compose.is_file():
        subprocess.run(
            ["docker", "compose", "-f", str(compose), "up", "-d", "--wait"], cwd=ROOT, check=True
        )
    if (ROOT / "alembic.ini").is_file() and not args.no_db:
        subprocess.run(["uv", "run", "alembic", "upgrade", "head"], cwd=ROOT, check=True)

    env = dict(os.environ)
    env.setdefault("PYTHONPATH", str(ROOT / "src"))
    api = subprocess.Popen(
        ["uv", "run", "uvicorn", "composition.app:app", "--reload", "--port", str(args.api_port)],
        cwd=ROOT,
        env=env,
    )
    web = subprocess.Popen(
        ["npm", "--prefix", "web", "run", "dev", "--", "--port", str(args.web_port)],
        cwd=ROOT,
    )

    def _shutdown(_signum: int, _frame: object) -> None:
        api.terminate()
        web.terminate()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)
    try:
        return api.wait() or web.wait()
    finally:
        for proc in (api, web):
            if proc.poll() is None:
                proc.terminate()


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for scripts/dev.py."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    doc = sub.add_parser("doctor", help="Check local Python, uv, Node, npm, and Docker readiness")
    doc.add_argument("--json", action="store_true")
    doc.add_argument("--require-docker", action="store_true")
    doc.set_defaults(func=_cmd_doctor)

    up = sub.add_parser("up", help="Start Postgres (if configured), FastAPI, and Vite dev server")
    up.add_argument("--no-db", action="store_true")
    up.add_argument("--api-port", type=int, default=8100)
    up.add_argument("--web-port", type=int, default=5173)
    up.set_defaults(func=_cmd_up)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
