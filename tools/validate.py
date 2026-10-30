"""Run the repository's repeatable local quality checks."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = Path(os.environ.get("WP23_FRONTEND_ROOT", ROOT / "frontend")).resolve()
BACKEND = ROOT / "backend"


def run(
    command: Sequence[str],
    *,
    env: dict[str, str] | None = None,
    cwd: Path = ROOT,
) -> int:
    print(f"+ [{cwd}] {' '.join(command)}", flush=True)
    try:
        completed = subprocess.run(command, cwd=cwd, env=env, check=False)
    except FileNotFoundError as error:
        print(
            f"ERROR: required executable not found: {command[0]} ({error})",
            file=sys.stderr,
        )
        print("exit status: 127", flush=True)
        return 127
    return completed.returncode


def checks() -> list[tuple[list[str], Path]]:
    if not (ROOT / "node_modules").is_dir():
        raise RuntimeError(
            "Root dependencies are absent. Run `npm ci --ignore-scripts` from the repository root "
            "(PowerShell: npm.cmd ci --ignore-scripts --cache .npm-cache-wp23)."
        )
    if not (FRONTEND / "node_modules").is_dir():
        raise RuntimeError(
            "Frontend dependencies are absent. Run `npm ci --include=dev --ignore-scripts` from frontend "
            "(PowerShell: Set-Location frontend; npm.cmd ci --include=dev --ignore-scripts; Set-Location ..), "
            "or recover with `npm install --include=dev --ignore-scripts`."
        )
    npm = "npm.cmd" if os.name == "nt" else "npm"
    python = sys.executable

    def npm_at(directory: Path, *args: str) -> tuple[list[str], Path]:
        """Build npm commands with platform-correct working directory.

        POSIX runs npm directly with subprocess cwd=directory. Windows runs npm.cmd
        through cmd.exe via Python because batch launchers need shell handling; the
        wrapper changes to directory and quotes the complete command before launch.
        """
        if os.name == "nt":
            command = [
                sys.executable,
                "-c",
                (
                    "import os, subprocess, sys; os.chdir(sys.argv[1]); "
                    "command = [sys.argv[2], *sys.argv[3:]]; "
                    "cmd = os.environ.get('COMSPEC', 'cmd.exe'); "
                    "command_line = subprocess.list2cmdline(command); "
                    "raise SystemExit(subprocess.call( "
                    "[cmd, '/d', '/s', '/c', command_line]))"
                ),
                str(directory),
                npm,
                *args,
            ]
            return command, ROOT
        return [npm, *args], directory

    def py(*args: str) -> list[str]:
        return [python, *args]

    return [
        (py("-m", "ruff", "format", "--check", "backend/src", "backend/tests"), ROOT),
        (py("-m", "ruff", "check", "backend/src", "backend/tests"), ROOT),
        (py("-m", "mypy", "--config-file", "backend/pyproject.toml"), ROOT),
        (py("-m", "unittest", "discover", "-s", "backend/tests", "-v"), ROOT),
        npm_at(FRONTEND, "run", "format:check"),
        npm_at(FRONTEND, "run", "lint"),
        npm_at(FRONTEND, "run", "typecheck"),
        npm_at(FRONTEND, "test"),
        (
            py(
                "-m",
                "pip_audit",
                "--strict",
                "--vulnerability-service",
                "osv",
                "--cache-dir",
                str(
                    Path(os.environ.get("WP23_TEMP_DIR", ROOT / ".wp23-tmp"))
                    / "pip-audit-cache"
                ),
                "--requirement",
                "backend/requirements-audit.txt",
            ),
            ROOT,
        ),
        npm_at(FRONTEND, "audit"),
        npm_at(ROOT, "audit"),
    ]


def self_test() -> int:
    """Prove a failing subprocess is propagated without touching repository files."""
    sentinel = [sys.executable, "-c", "raise SystemExit(23)"]
    status = run(sentinel)
    if status == 23:
        print("PASS: injected subprocess exit 23 propagated unchanged")
        return 0
    print(f"FAIL: expected injected exit 23, received {status}", file=sys.stderr)
    return 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--self-test", action="store_true", help="verify subprocess failure propagation"
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if sys.version_info < (3, 11):
        print("ERROR: Python 3.11 or newer is required.", file=sys.stderr)
        return 2
    print(f"Python {sys.version.split()[0]}", flush=True)
    try:
        commands = checks()
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BACKEND / "src") + os.pathsep + env.get("PYTHONPATH", "")
    for command, cwd in commands:
        result = run(command, env=env, cwd=cwd)
        print(f"exit status: {result}", flush=True)
        if result:
            print(f"FAILED (exit {result}): {' '.join(command)}", file=sys.stderr)
            return result
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
