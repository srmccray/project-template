"""Local toolchain readiness checks for scripts/dev.py doctor."""

from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ToolCheck:
    """Status of a single local development dependency."""

    available: bool
    required: bool
    version: str | None = None
    path: str | None = None


def _run_version(cmd: list[str]) -> str | None:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False)
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    out = (proc.stdout or proc.stderr).strip().splitlines()
    return out[0].strip() if out else ""


def inspect_toolchain(*, require_docker: bool = False) -> dict[str, object]:
    """Inspect Python, uv, Node, npm, and Docker readiness."""
    py_ok = sys.version_info >= (3, 13)
    py_check = ToolCheck(
        available=py_ok,
        required=True,
        version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        path=sys.executable,
    )

    uv_path = shutil.which("uv")
    uv_ver = _run_version([uv_path, "--version"]) if uv_path else None
    uv_check = ToolCheck(available=bool(uv_ver), required=True, version=uv_ver, path=uv_path)

    node_path = shutil.which("node")
    node_ver = _run_version([node_path, "--version"]) if node_path else None
    node_check = ToolCheck(
        available=bool(node_ver), required=True, version=node_ver, path=node_path
    )

    npm_path = shutil.which("npm")
    npm_ver = _run_version([npm_path, "--version"]) if npm_path else None
    npm_check = ToolCheck(available=bool(npm_ver), required=True, version=npm_ver, path=npm_path)

    docker_path = shutil.which("docker")
    docker_ver = _run_version([docker_path, "--version"]) if docker_path else None
    docker_check = ToolCheck(
        available=bool(docker_ver),
        required=require_docker,
        version=docker_ver,
        path=docker_path,
    )

    checks = {
        "python": asdict(py_check),
        "uv": asdict(uv_check),
        "node": asdict(node_check),
        "npm": asdict(npm_check),
        "docker": asdict(docker_check),
    }
    ok = all(item["available"] for item in checks.values() if item["required"])
    return {"ok": ok, "checks": checks}
