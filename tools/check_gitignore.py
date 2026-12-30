"""Verify that representative local, secret, and generated paths stay ignored."""

from __future__ import annotations

import subprocess
import sys

CASES = {
    ".env": "root environment secrets",
    ".env.local": "environment-specific secrets",
    ".venv/bin/python": "Python virtual environments",
    "backend/.venv/bin/python": "backend virtual environments",
    "frontend/node_modules/.bin/vite": "frontend dependencies",
    "backend/build/lib/pharma_expert": "backend build output",
    "frontend/dist/index.html": "frontend build output",
    "local_data/scientific-corpus.pdf": "local source corpus",
    "reports/validation.log": "generated reports and logs",
    "backend/__pycache__/module.pyc": "Python cache files",
    "backend/pharma_expert.egg-info/PKG-INFO": "Python package metadata",
}


def main() -> int:
    failures: list[str] = []
    for path, category in CASES.items():
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", path],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            failures.append(f"{category}: {path}")
    if failures:
        print("FAIL: required ignore rules are missing:", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print(f"PASS: {len(CASES)} representative secret/local/generated paths are ignored")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
