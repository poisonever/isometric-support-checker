"""Bootstrap and launch the local Streamlit app on this computer."""

from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import sys
from pathlib import Path

MINIMUM_PYTHON = (3, 10)
PROJECT_ROOT = Path(__file__).resolve().parent


def check_python_version(major: int, minor: int) -> None:
    if (major, minor) < MINIMUM_PYTHON:
        required = ".".join(map(str, MINIMUM_PYTHON))
        raise RuntimeError(f"Python {required}+ is required; found {major}.{minor}.")


def venv_python_path(project_root: Path, system: str | None = None) -> Path:
    system = system or platform.system()
    if system == "Windows":
        return project_root / ".venv" / "Scripts" / "python.exe"
    return project_root / ".venv" / "bin" / "python"


def requirements_fingerprint(requirements_path: Path) -> str:
    return hashlib.sha256(requirements_path.read_bytes()).hexdigest()


def run_checked(command: list[str], project_root: Path, action: str) -> None:
    result = subprocess.run(command, cwd=project_root, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"{action} failed (exit code {result.returncode}); see the output above.")


def check_venv_python(python_path: Path, project_root: Path) -> None:
    result = subprocess.run(
        [str(python_path), "-c", "import sys; print('%s.%s' % sys.version_info[:2])"],
        cwd=project_root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or "no error details returned"
        raise RuntimeError(f"Could not inspect the project virtual environment Python: {detail}")
    try:
        major, minor = (int(part) for part in result.stdout.strip().split(".")[:2])
    except (ValueError, TypeError) as exc:
        raise RuntimeError("Could not parse the project virtual environment Python version.") from exc
    check_python_version(major, minor)


def prepare_environment(project_root: Path = PROJECT_ROOT) -> Path:
    check_python_version(sys.version_info.major, sys.version_info.minor)
    requirements_path = project_root / "requirements.txt"
    if not requirements_path.is_file():
        raise RuntimeError(f"Requirements file not found: {requirements_path}")

    python_path = venv_python_path(project_root)
    if not python_path.is_file():
        print("Creating local .venv...", flush=True)
        run_checked(
            [sys.executable, "-m", "venv", str(project_root / ".venv")],
            project_root,
            "Virtual environment creation",
        )
    if not python_path.is_file():
        raise RuntimeError(f"Virtual environment Python was not created: {python_path}")
    check_venv_python(python_path, project_root)

    marker = project_root / ".venv" / ".requirements.sha256"
    fingerprint = requirements_fingerprint(requirements_path)
    installed_fingerprint = marker.read_text(encoding="utf-8").strip() if marker.is_file() else ""
    if installed_fingerprint != fingerprint:
        print("Installing project dependencies (first run or requirements changed)...", flush=True)
        run_checked(
            [str(python_path), "-m", "pip", "install", "-r", str(requirements_path)],
            project_root,
            "Dependency installation",
        )
        marker.write_text(fingerprint + "\n", encoding="utf-8")
    return python_path


def launch_app(project_root: Path = PROJECT_ROOT) -> int:
    python_path = prepare_environment(project_root)
    environment = os.environ.copy()
    environment["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    command = [
        str(python_path),
        "-m",
        "streamlit",
        "run",
        str(project_root / "app.py"),
        "--server.address",
        "127.0.0.1",
    ]
    print("Starting Isometric Support Checker at http://127.0.0.1:8501", flush=True)
    try:
        result = subprocess.run(command, cwd=project_root, env=environment, check=False)
    except KeyboardInterrupt:
        return 130
    if result.returncode != 0:
        raise RuntimeError(f"Streamlit exited with code {result.returncode}.")
    return 0


def main() -> int:
    try:
        return launch_app()
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())