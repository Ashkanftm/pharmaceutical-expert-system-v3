# WP-2.2 — Select and lock the technology stack

**Date:** 2026-10-30 (Asia/Tehran)  
**Status:** CLOSED — 2026-10-30. All 12 listed criteria are supported by the owner-approved baseline and recorded evidence. This work-package closure is recorded on `wp-2.2-mypy-environment-fix` pending integration into `main`; PR #2 remains open and unmerged.
**Scope:** Requirements 2.2.1–2.2.12 only. No WP-2.3 work performed.

## Controlling decision

The owner-approved baseline in `docs/DECISIONS.md` selects FastAPI/Pydantic for the versioned API and PostgreSQL as the canonical relational database, with SQLite only as a local/test adapter. Earlier `http.server` and manual-validation decisions remain historical and are explicitly superseded. This selection does not claim a PostgreSQL driver, runtime, server, schema, migrations, repository, or live connection. Those are deferred to relevant implementation/infrastructure work packages.

## Requirement disposition

| ID | Disposition | Evidence |
|---|---|---|
| 2.2.1 | SELECTED / VERIFIED | Python `>=3.11,<3.15`; clean Python 3.14.7 locked environment and checks. |
| 2.2.2 | SELECTED / VERIFIED | TypeScript 7.0.2, React/React DOM 19.3.1; Node 24.21.0, npm 11.19.0. |
| 2.2.3 | SELECTED / VERIFIED | FastAPI 0.135.2, `/api/v1` REST/JSON, generated OpenAPI; endpoint tests pass. |
| 2.2.4 | SELECTED / VERIFIED | Owner-approved PostgreSQL canonical relational database; SQLite local/test adapter. Driver/server/schema/migrations are deferred and not claimed. |
| 2.2.5 | SELECTED / VERIFIED | Scientific computation remains Python standard library; no additional scientific package selected. |
| 2.2.6 | SELECTED / VERIFIED | Pydantic 2.13.4; strict extra-field rejection and domain validation covered. |
| 2.2.7 | VERIFIED | unittest 50 tests (2 skips); pytest 48 passed, 2 skipped, 4 subtests; frontend 15/15. |
| 2.2.8 | SELECTED / VERIFIED | Ruff 0.16.9, Mypy 2.4.0, TypeScript compiler; checks pass. |
| 2.2.9 | VERIFIED | Clean locked-environment installed package license expressions recorded below; lock includes release upload metadata. |
| 2.2.10 | SELECTED / VERIFIED | `pyproject.toml` pins compatible runtime and tooling versions. |
| 2.2.11 | VERIFIED | `backend/uv.lock` hashes; frontend lock; clean locked sync and `npm ci`. |
| 2.2.12 | VERIFIED | Clean backend locked sync and recorded backend/frontend tests, typing, lint, audits, and build. |

## Direct packages and license metadata

Runtime: FastAPI 0.135.2 (MIT), Pydantic 2.13.4 (MIT), Uvicorn 0.41.0 (BSD-3-Clause). Test: httpx2 2.16.0 (BSD-3-Clause), pytest 9.2.0 (MIT). Lint/type: Ruff 0.16.9 (MIT), Mypy 2.4.0 (MIT). Build backend: setuptools 84.2.1. License expressions above came from installed `.dist-info` metadata in the clean locked environment. No setuptools license is asserted: that build backend was not installed as a distribution in the runtime environment.

Lock upload metadata shows published releases including httpx2 2.16.0 (2026-10-21), pytest 9.2.0 (2026-10-27), and Ruff 0.16.9 (2026-09-24). These dates establish published releases only, not broader maintenance claims.

## Verification

- Clean `uv sync --locked --extra test --extra lint --extra mypy`: exit 0; 29 packages installed/checked from 30 resolved entries.
- unittest: 50 run, 2 skipped. pytest: 48 passed, 2 skipped, 4 subtests.
- Ruff check/format: pass; 22 files. Mypy: 15 source files, no issues.
- Frontend `npm ci`, typecheck, tests (15 passed), build, `npm audit --audit-level=low`: pass; zero reported vulnerabilities.
- Python pip-audit against locked packages plus setuptools: no known vulnerabilities (prior recorded execution).
- `/api/v1/status` returns `database_decision=postgresql_canonical`, `runtime_storage=sqlite_or_memory`, `postgresql_runtime=not_configured`; covered by API test.
- `git diff --check`: pass.

## Closeout boundary

WP-2.2 is closed as technology selection and lockfile work. PostgreSQL driver/repository/runtime, server provisioning, schema/migrations, and live integration remain deferred implementation/infrastructure work; none is claimed.

## Closure record (2026-10-30)

Closed after technical acceptance of all 12 criteria and successful current-head WP-2.2 CI. Push run 41087178560 and PR run 41087190767 passed all three jobs: Backend (lock, types, lint, tests), Frontend (clean install, types, tests, build), and Dependency vulnerability audits. Earlier local evidence is retained above and in `reports/wp-2.2-execution-report.md`.

The separate Quality checks workflow run 41087190894 fails at **Install locked root dependencies** because root `npm ci` requires a root lockfile that is absent. The same failure existed on base `main` in run 41075683837; it is inherited and outside WP-2.2 scope. It does not change the WP-2.2 CI result. Dependency audits are not SAST/CodeQL or secret scanning.

PR #2 remains open, non-draft, and unmerged. Branch-protection required-check settings remain unavailable to inspect (GitHub API 403). This closure status exists on this feature branch only and will not appear on `main` until PR #2 is integrated. No WP-2.3 work was started.
