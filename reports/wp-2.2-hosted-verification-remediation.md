# WP-2.2 Hosted Verification and Remediation Report

**Date:** 2026-10-30  
**Work package:** WP-2.2 — Select and lock the technology stack  
**Repository:** `Ashkanftm/pharmaceutical-expert-system-v3`  
**Base:** `main` at `cd72a85ca65c83ff06d1963d7a436a4f4aefd7e3`  
**Remediation branch:** `wp-2.2-verification-remediation`  
**Verified branch head:** `dc0838765dc945ffc2fd2a12c625992ec3f10813`  
**Hosted workflow run:** https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41054444069  
**Pull request:** https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/1  
**Status:** Historical hosted CI run passed on the remediation branch. That branch was subsequently integrated into main; the earlier draft PR status is historical.

## 1. Objective

Establish repeatable hosted verification for the WP-2.2 backend and frontend stack, resolve backend type-check findings, test the cross-stack local integration on Linux, and run current dependency vulnerability audits.

## 2. Changes made

- Added `.github/workflows/ci.yml` with separate backend, frontend, and dependency-audit jobs.
- Added project-local Mypy settings in `backend/pyproject.toml`; Mypy 2.4.0 is pinned in the workflow invocation.
- Corrected JSON serialization return typing in `assessment_api.py`.
- Added explicit repository/server types and safe address typing in `local_server.py`.
- Added explicit request/repository annotations in `local_assessment.py`.
- Made the Vite integration test resolve `npm` or `npm.cmd` according to the host platform in `backend/tests/test_local_proxy.py`.
- Provisioned Node.js and installed frontend dependencies in the backend job because the backend integration test launches Vite.
- Corrected Python audit requirements export to avoid mixing hash-pinned and unhashed requirements.

No runtime dependency versions or committed dependency lockfiles were changed. `main` was not modified.

## 3. Type-check discrepancy and remediation

The prior work notes referred to 24 backend type errors. The first reproducible hosted run with a pinned Mypy version and project-local configuration reported **13 errors in 3 files**, not 24. The 13 findings were:

- 5 unsafe `Any` return paths across the API adapters;
- 7 missing custom HTTP-server attribute declarations;
- 1 bytes/string formatting warning.

These were corrected through explicit return validation, typed repository factories and a typed HTTP server subclass, and a typed host-address conversion. The subsequent hosted run reported:

`Success: no issues found in 14 source files`

No blanket ignore, file exclusion, or error suppression was introduced.

## 4. Hosted verification results

Workflow run `41054444069` completed with overall conclusion **success** on 2026-10-30.

| Area | Check | Result |
|---|---|---|
| Backend environment | Python 3.14.7 setup | PASS |
| Backend dependency reproducibility | `uv lock --check --project backend` | PASS |
| Backend clean environment | `uv sync --project backend --locked --extra test --extra lint` | PASS |
| Backend static typing | Mypy 2.4.0, 14 source files | PASS — 0 issues |
| Backend lint | Ruff 0.16.9 | PASS |
| Backend formatting | Ruff format check, 21 files | PASS |
| Backend unittest | `unittest discover` | PASS — 48 tests |
| Backend pytest | `pytest -q backend/tests` | PASS — 48 tests, 4 subtests |
| Frontend clean install | Node 24.21.0 / npm 11.19.0 / `npm ci` | PASS — 24 packages |
| Frontend type check | `npm run typecheck` | PASS |
| Frontend tests | `npm test` | PASS — 15 passed, 0 failed |
| Frontend production build | `npm run build` | PASS |
| Python dependency audit | pip-audit 2.10.1 against locked backend dependencies plus setuptools and Mypy | PASS — no known vulnerabilities found |
| Frontend dependency audit | `npm audit --audit-level=low` | PASS — 0 vulnerabilities |

The backend integration test now runs on Ubuntu because the job explicitly provisions Node.js and performs a clean frontend install before running the Python test suite.

## 5. Security scope and limits

The successful scans are dependency vulnerability audits of the exported locked Python dependency set (plus the declared build backend and pinned Mypy tool) and the frontend npm dependency tree. They do **not** constitute a full source-code security assessment, CodeQL/SAST analysis, secret scan, runtime penetration test, or audit of the hosted runner/toolchain itself.

No claim is made that GitHub Code Scanning or Dependabot alert inventories were empty; those repository alert endpoints were not verified in this task.

## 6. Disposition

The following previously identified WP-2.2 verification gaps are now addressed with hosted evidence:

- Backend type-check configuration and the observed type errors;
- Linux reproducibility of the backend locked installation and tests;
- Frontend clean installation, type check, tests, and production build;
- Hosted CI execution;
- Current Python and npm dependency vulnerability audits.

The current hosted workflow passed on the remediation branch. The pull request remains **draft and unmerged**. This report does not itself merge the changes or alter the `main` branch.

WP-2.2's technology selection and lockfile conclusions remain separate from later work packages. No application feature work was started as part of this remediation.

## Follow-up: main regression and environment correction (2026-10-30)

The earlier run 41054444069 passed on the historical remediation branch. It does not establish that the later integrated main workflow passed. Main run 41075683743 failed only at Mypy because the CI step used isolated uvx without FastAPI/Pydantic installed. The correction uses the existing locked mypy extra in the backend project environment. The source code, strict Mypy policy, runtime stack, and lockfiles remain unchanged.

Final local verification passed: uv 0.13.6 lock check and locked sync (29 packages), strict Mypy 2.4.0 (15 files), Ruff lint and format (22 files), unittest (50 run, 2 Windows skips), pytest (48 passed, 2 skipped), clean frontend npm ci/typecheck/tests (15/15)/production build in a hash-matched isolated mirror, Python pip-audit 2.10.1 (no known vulnerabilities), and npm audit (zero vulnerabilities). The direct frontend npm ci hit Windows EPERM on a loaded Rolldown native file; the isolated clean install passed. Hosted verification remains pending publication.

Python/npm audits are dependency vulnerability audits only, not SAST/CodeQL, secret scanning, runtime security testing, or a general source security assessment. No Code Scanning/Dependabot inventory status is inferred.


## Follow-up: PR #2 nested project path correction (2026-10-30)

PR #2 is open, non-draft, and targets `main`: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/2. Run 41085687750 failed in backend **Static type check** with `error: Project directory backend does not exist`. The Mypy step's `working-directory: backend` combined with `--project backend`, making uv look for `backend/backend`. This failure is distinct from the earlier uvx dependency visibility issue; the locked backend environment now installs FastAPI, Pydantic, and Mypy correctly.

The follow-up removes `working-directory: backend` and runs from repository root: `uv run --project backend --extra mypy mypy --config-file backend/pyproject.toml backend/src`. The exact command passed locally with no issues in 15 source files. The locked sync retains `--extra mypy`; no pins, lockfiles, application source, Mypy strictness, or unrelated workflow jobs changed. The correction is being committed and pushed on the existing branch, and the existing PR will receive it. The next hosted run must pass before WP-2.2 is fully closed; no hosted success is claimed yet.


## Final hosted verification follow-up (2026-10-30)

Technical acceptance: COMPLETE - 12 of 12 criteria verified. PR #2 remains open and unmerged, targeting main: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/2. Verified head: 3721638aca355dbc7f4406e5f2185dd18c106e88. Hosted workflow 41086200138 succeeded on that exact SHA: https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41086200138. All jobs passed: Frontend - clean install, types, tests, build (124167888297); Dependency vulnerability audits (124167888709); Backend - lock, types, lint, tests (124167888754).

Backend lock and locked install passed; Mypy: Success: no issues found in 15 source files; Ruff lint and format passed; unittest: 50 tests successful (4 subtests); pytest: 50 passed (4 subtests). Frontend clean npm ci, typecheck, 15 tests, and production build passed. pip-audit found no known vulnerabilities; npm audit found 0 vulnerabilities. Both the original isolated uvx environment failure and subsequent nested project path failure are resolved.

Windows in-place npm ci encountered EPERM on a loaded Rolldown native file. An isolated clean install and hosted Linux clean npm ci passed. Audits are dependency vulnerability checks only: no SAST/CodeQL, secret scan, or runtime security assessment is claimed. Administrative integration into main and formal closure remain pending owner-authorized merge. No merge, PR closure, main modification, or WP-2.3 work occurred.


## Final scope clarification (2026-10-30)

WP-2.2 acceptance criteria: 12/12 technically verified. On latest head `0d0e2f2a2478dac1af5cf9e62df37bd9cee2746d`, the WP-2.2 Continuous Integration workflow passed all three jobs in both push run 41086857068 and PR run 41086865991: Backend (lock, types, lint, tests); Frontend (clean install, types, tests, build); and Dependency vulnerability audits.

The separate `.github/workflows/quality.yml` Quality checks workflow failed its `validate` job at **Install locked root dependencies** in PR run 41086865981. Its log shows `npm ci` usage/EUSAGE because the repository root has no root npm lockfile. The same workflow, job, and step failed on base `main` commit `593eb0865655fcca8e7494f47593266f1e5534b2` in run 41075683837, establishing this as pre-existing and outside WP-2.2 scope. The workflow and root dependency setup were not changed. Do not interpret WP-2.2 CI success as all PR workflows/checks being green.

Branch protection required-check status could not be inspected: the GitHub endpoint returned 403 `Resource not accessible by integration`. PR metadata reports PR #2 open, non-draft, and mergeable, but this does not establish whether required checks are satisfied. PR #2 remains open and unmerged. No WP-2.3 work was started.

Dependency audits cover known dependency vulnerabilities only; no SAST/CodeQL or secret scanning is claimed.
