"""Apply Alembic migrations to DATABASE_URL (or --url). Usage: uv run python scripts/migrate.py"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from alembic.config import Config

from alembic import command

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from core.settings import Settings  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="SQLAlchemy async URL; defaults to DATABASE_URL")
    args = parser.parse_args(argv)
    url = args.url or Settings().database_url
    if url:
        os.environ["DATABASE_URL"] = url
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "alembic"))
    command.upgrade(cfg, "head")
    print("OK: migrations at head")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
