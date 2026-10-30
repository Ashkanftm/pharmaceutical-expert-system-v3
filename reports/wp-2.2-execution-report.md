# WP-2.2 Execution Report — 2026-10-30

**Status: CLOSED within the defined 12-item technology-selection scope.** PostgreSQL is selected as canonical. Its driver/repository/runtime, server, schema/migrations, and live integration are deferred implementation/infrastructure work and are not claimed.

## Closeout corrections

- Corrected requirement 2.2.4 from partial to SELECTED / VERIFIED per the owner-approved PostgreSQL decision.
- Corrected `/api/v1/status` to distinguish the decision (`postgresql_canonical`) from current local storage (`sqlite_or_memory`) and runtime (`not_configured`); API test asserts all fields.
- Marked historical `http.server`/manual-validation decisions explicitly superseded while retaining them as history. Preserved `reports/wp-2.2-pre-closeout-latest-task-report.md`.
- All 12 criterion dispositions and evidence are in `docs/work-packages/WP-2.2-technology-stack.md`.

## Direct backend packages

Installed `.dist-info` metadata in the clean locked environment: FastAPI 0.135.2 — MIT; Pydantic 2.13.4 — MIT; Uvicorn 0.41.0 — BSD-3-Clause; httpx2 2.16.0 — BSD-3-Clause; pytest 9.2.0 — MIT; Ruff 0.16.9 — MIT; Mypy 2.4.0 — MIT. Setuptools 84.2.1 is the build backend; no license is asserted because it was not installed as a distribution in the clean runtime environment. Lock upload dates include httpx2 2026-10-21, pytest 2026-10-27, Ruff 2026-09-24; those demonstrate releases, not generalized maintenance claims.

## Verification

| Command | Result |
|---|---|
| `uv sync --locked --extra test --extra lint --extra mypy` (clean env) | Exit 0; 29 installed/checked, 30 resolved entries |
| `pytest -q backend/tests` | 48 passed, 2 skipped, 4 subtests |
| `python -m unittest discover -s backend/tests` | 50 run, 2 skipped |
| `ruff check backend/src backend/tests` | Pass |
| `ruff format --check backend/src backend/tests` | Pass; 22 files |
| `mypy --config-file backend/pyproject.toml backend/src` | Pass; 15 source files, no issues |
| Frontend npm ci/typecheck/tests/build/audit | Prior recorded pass; 15 tests, zero reported vulnerabilities |
| Python pip-audit locked packages plus setuptools | Prior recorded pass; no known vulnerabilities |
| `git diff --check` | Pass |

No WP-2.3 work, commit, push, PR, or remote branch change.

## 2026-10-30 authoritative V3 CI closeout follow-up

**Branch:** wp-2.2-mypy-environment-fix from origin/main at 593eb0865655fcca8e7494f47593266f1e5534b2.

The prior hosted pass (41054444069, remediation branch, PR #1) is historical evidence for that branch revision. After integration, the later main run 41075683743 failed only in backend Mypy: the workflow installed Mypy through isolated uvx, while the tool environment lacked the locked FastAPI/Pydantic application dependencies. Its missing implementation/stub and related model/decorator typing diagnostics are environment-resolution fallout; the package source and pins do not require suppressions.

The workflow now syncs the already-locked mypy optional extra and runs uv run --project backend --extra mypy mypy --config-file pyproject.toml src in the project environment. This exposes the locked FastAPI and Pydantic packages to Mypy and leaves strict checking enabled. No lockfile, package pin, source code, or technology choice changed.

## Verification and publication disposition

Local verification on Windows completed 2026-10-30:

- uv 0.13.6 lock check: PASS; 55 packages resolved.
- Locked backend sync with test, lint, and mypy extras: PASS; 29 packages checked.
- Strict Mypy 2.4.0: PASS; 15 source files, no issues. FastAPI/Pydantic imports resolve in the locked application environment.
- Ruff lint and format check: PASS; 22 files.
- Backend unittest: PASS; 50 run, 2 expected Windows skips.
- Backend pytest: PASS; 48 passed, 2 expected skips, 4 subtests; one Windows pytest-cache warning, exit 0.
- Clean frontend npm ci, typecheck, tests (15/15), and production build: PASS in the existing hash-matched isolated frontend mirror.
- Python pip-audit 2.10.1 against exported locked requirements plus setuptools and Mypy: PASS; no known vulnerabilities.
- Frontend npm audit: PASS; zero vulnerabilities.
- Root frontend npm ci could not unlink an in-use Rolldown native binary (Windows EPERM). No process was stopped or retry made against the live install; clean install and all checks passed in the isolated hash-matched mirror.

The audits above cover dependency vulnerability data only. They are not SAST/CodeQL, secret scanning, runtime security testing, or a general source security assessment. WP-2.3 was not started. No merge is authorized or performed.

**Publication:** branch wp-2.2-mypy-environment-fix was pushed at bd60d5231aa03f6fa930b1d677cb13796c28d22f. Suggested PR target is https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/compare/main...wp-2.2-mypy-environment-fix?expand=1. PR creation through GitHub REST returned 401 Requires authentication. Public Actions API returned 404, so hosted CI status and logs cannot be inspected from this unauthenticated session. No PR is confirmed created and no hosted pass is claimed. WP-2.2 implementation and local verification are complete; administrative/hosted closeout remains pending authenticated PR creation and green hosted CI. No merge was performed.

## 2026-10-30 follow-up: PR #2 Static type check path correction

PR #2 is open and non-draft, targeting `main`: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/2. Hosted run 41085687750 failed in the backend job's **Static type check** step with the exact error `error: Project directory backend does not exist`. The step set `working-directory: backend` while also passing `--project backend`, which made uv resolve a nested `backend/backend` path. This was a path error, distinct from the earlier uvx dependency visibility failure; the locked backend environment installs FastAPI, Pydantic, and Mypy correctly.

Removed the step's `working-directory` and set the command to `uv run --project backend --extra mypy mypy --config-file backend/pyproject.toml backend/src`, running from the repository root. The exact command passes locally with no issues in 15 source files. `--extra mypy` remains on the locked backend sync. No dependency pins, lockfiles, source, strictness, or unrelated workflow jobs changed. Hosted success is pending the next run; the new run must be green before WP-2.2 is considered fully closed. This correction is being committed and pushed to the existing branch; PR #2 will receive it automatically.


## Final hosted verification follow-up (2026-10-30)

Technical acceptance: COMPLETE - 12 of 12 criteria verified. PR #2 remains open and unmerged, targeting main: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/2. Verified head: 3721638aca355dbc7f4406e5f2185dd18c106e88. Hosted workflow 41086200138 succeeded on that exact SHA: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41086200138. All jobs passed: Frontend - clean install, types, tests, build (124167888297); Dependency vulnerability audits (124167888709); Backend - lock, types, lint, tests (124167888754).

Backend lock and locked install passed; Mypy: Success: no issues found in 15 source files; Ruff lint and format passed; unittest: 50 tests successful (4 subtests); pytest: 50 passed (4 subtests). Frontend clean npm ci, typecheck, 15 tests, and production build passed. pip-audit found no known vulnerabilities; npm audit found 0 vulnerabilities. Both the original isolated uvx environment failure and subsequent nested project path failure are resolved.

Windows in-place npm ci encountered EPERM on a loaded Rolldown native file. An isolated clean install and hosted Linux clean npm ci passed. Audits are dependency vulnerability checks only: no SAST/CodeQL, secret scan, or runtime security assessment is claimed. Administrative integration into main and formal closure remain pending owner-authorized merge. No merge, PR closure, main modification, or WP-2.3 work occurred.


## Final scope clarification (2026-10-30)

WP-2.2 acceptance criteria: 12/12 technically verified. On latest head `0d0e2f2a2478dac1af5cf9e62df37bd9cee2746d`, the WP-2.2 Continuous Integration workflow passed all three jobs in both push run 41086857068 and PR run 41086865991: Backend (lock, types, lint, tests); Frontend (clean install, types, tests, build); and Dependency vulnerability audits.

The separate `.github/workflows/quality.yml` Quality checks workflow failed its `validate` job at **Install locked root dependencies** in PR run 41086865981. Its log shows `npm ci` usage/EUSAGE because the repository root has no root npm lockfile. The same workflow, job, and step failed on base `main` commit `593eb0865655fcca8e7494f47593266f1e5534b2` in run 41075683837, establishing this as pre-existing and outside WP-2.2 scope. The workflow and root dependency setup were not changed. Do not interpret WP-2.2 CI success as all PR workflows/checks being green.

Branch protection required-check status could not be inspected: the GitHub endpoint returned 403 `Resource not accessible by integration`. PR metadata reports PR #2 open, non-draft, and mergeable, but this does not establish whether required checks are satisfied. PR #2 remains open and unmerged. No WP-2.3 work was started.

Dependency audits cover known dependency vulnerabilities only; no SAST/CodeQL or secret scanning is claimed.
