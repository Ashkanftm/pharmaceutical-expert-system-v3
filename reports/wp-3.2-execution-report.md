# WP-3.2 Runnable Skeleton Execution Report

Date: 2026-10-31
Branch: `wp-3.2-runnable-skeleton`
Base: clean `main` at `040664b73f68ffd067c3a95bc53a3b50ccf22973`

## Per-step disposition

| Step                                 | Status | Evidence                                                                            |
| ------------------------------------ | ------ | ----------------------------------------------------------------------------------- |
| 3.2.1 Create entry point             | CLOSED | `python -m pharma_expert.api`; process test starts Uvicorn.                         |
| 3.2.2 Load configuration             | CLOSED | Composition Settings loader; defaults and overrides covered by configuration tests. |
| 3.2.3 Validate startup configuration | CLOSED | Invalid-host process exits 2 with actionable diagnostic before bind.                |
| 3.2.4 Health endpoint                | CLOSED | Process test gets HTTP 200 and alive JSON from `/health/live`.                      |
| 3.2.5 Readiness endpoint             | CLOSED | Bounded poll of `/health/ready` receives HTTP 200 after composition.                |
| 3.2.6 Structured errors              | CLOSED | Unknown route 404 stable body; invalid request 422 tested.                          |
| 3.2.7 Correlation IDs                | CLOSED | Echo, body/log correlation, unsafe newline replacement, generated ID tested.        |
| 3.2.8 Structured logs                | CLOSED | JSON timestamp/level/event/request fields and duration parsed in tests.             |
| 3.2.9 Integration test               | CLOSED | TestClient and subprocess integration coverage added.                               |
| 3.2.10 Start locally                 | CLOSED | Process test starts on dynamic loopback port and observes readiness.                |
| 3.2.11 Call health                   | CLOSED | Process test verifies health status and JSON.                                       |
| 3.2.12 Trigger known error           | CLOSED | Process test verifies unknown-route 404 and request ID in body.                     |
| 3.2.13 Stop/restart                  | CLOSED | Test stops/waits, restarts on same port, verifies readiness, stops/waits.           |
| 3.2.14 Diagnose startup failure      | CLOSED | Invalid host exits 2; port probe confirms no listener.                              |

## Verification

- Focused pytest: exit 0; 14 passed, 4 subtests passed.
- Ruff lint: exit 0; all checks passed. Format check: exit 0; 36 files formatted.
- Strict mypy: exit 0; 26 source files, no issues.
- Full pytest: exit 0; 70 passed, 2 skipped, 105 subtests passed. Skips cover POSIX permission modes unavailable on Windows.
- Documented `uv run ... quality_check.py`: exit 1 before execution because `uv` is not installed/on PATH.
- `tools/quality_check.py` invoked using backend venv Python: exit 0. Backend checks, unittest, Prettier, frontend lint/typecheck, frontend tests (15 passed), pip-audit (no known vulnerabilities), npm audit (0 vulnerabilities) passed. pip-audit showed a cache permission warning but returned 0.
- `git diff --check`: exit 0; Git reported line-ending conversion notices only.
- `tests/test_fastapi_process.py`: exit 0; 2 passed in 7.97 seconds, including lifecycle, restart, request/error/log and invalid-config evidence.

## Manual runtime attempt and cleanup

A separate PowerShell manual wrapper failed its first readiness poll (script exit 1), while captured Uvicorn output showed a child on 127.0.0.1:56904 and HTTP 200 readiness events. The wrapper did not reach cleanup. Inspection found two matching task processes (PIDs 14228 and 2056); those exact `python -m pharma_expert.api` processes were stopped. Follow-up showed no API worker and no listener on port 56904. The passing subprocess integration test independently verifies the required lifecycle with cleanup in tearDown.

## Files changed

- `backend/src/pharma_expert/api/__main__.py`: validated canonical Uvicorn entry point.
- `backend/src/pharma_expert/api/app.py`: settings/runtime composition, probes, error mapping, correlation and safe logs, lazy `app` compatibility.
- `backend/src/pharma_expert/infrastructure/logging.py`: timestamped structured JSON formatter.
- `backend/tests/test_assessment_api.py`: API lifecycle/error/ID/log integration coverage.
- `backend/tests/test_fastapi_process.py`: subprocess lifecycle/restart/startup failure coverage.
- `backend/tests/test_architecture_boundaries.py`: startup composition assertion aligned with WP-3.1.
- `README.md`: canonical run/config/probe/error/log/diagnosis instructions.
- This report and `reports/latest_task_report.md`.

## Architecture, limitations, exit gate

Composition owns validated settings, process logging setup, concrete adapter selection and runtime construction; API owns HTTP transport. Standard-library server routes remain intact. Health is storage independent. Readiness means local runtime composition succeeded and does not claim PostgreSQL availability. Probes do not mutate persistent data; logs exclude bodies and exception text. PostgreSQL runtime, identity and durable audit remain out of scope.

## Post-implementation correctness review (2026-10-31)

The review reproduced a confirmed correlation defect: Starlette's generic Exception handler executes outside the user middleware context, after its contextvar reset. Before correction, a controlled RuntimeError with X-Request-ID: known:123 returned a safe 500 body with an empty ID, no response ID header, and request_failed with an empty ID.

The validated request ID is now stored on request.state and used by error responses/logging where outer exception handling cannot rely on the contextvar. The generic 500 response explicitly includes X-Request-ID; exception text remains omitted. Added TestClient regression coverage with raise_server_exceptions=False, exact safe JSON assertion, header/body/log correlation, and rejection/replacement of an incoming newline ID.

### Final evidence

| Check                                                                            | Result                                                                                                                                                                                                         |
| -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Backend pytest (.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests) | PASS; 72 passed, 2 skipped, 105 subtests. Skips are Windows POSIX permission checks.                                                                                                                           |
| Ruff format and lint                                                             | PASS; 36 files formatted, all checks passed.                                                                                                                                                                   |
| Strict Mypy                                                                      | PASS; no issues in 26 source files.                                                                                                                                                                            |
| Repository quality validator via backend venv                                    | PASS (exit 0); backend unittest 74 ran/2 skipped, frontend format/lint/typecheck/15 tests pass, pip-audit no known vulnerabilities, npm audit 0 vulnerabilities. pip-audit emitted a cache permission warning. |
| git diff --check                                                                 | PASS (exit 0); only line-ending notices.                                                                                                                                                                       |
| API process/listener cleanup                                                     | PASS; process integration test handles termination; final process/listener inspection found none.                                                                                                              |
| Branch/worktree                                                                  | PASS; branch wp-3.2-runnable-skeleton, HEAD remains 040664b73f68ffd067c3a95bc53a3b50ccf22973; changes remain uncommitted.                                                                                      |

### Updated step dispositions

Steps 3.2.1–3.2.6 and 3.2.8–3.2.14 remain CLOSED with prior evidence. Step 3.2.7 is CLOSED after the request-state correction and passing 500/unsafe-ID regression tests. Composition before bind, lazy app compatibility, canonical python -m pharma_expert.api, database path propagation, readiness following local runtime construction, PostgreSQL not falsely reported ready, payload/secret-free API logs, and unchanged standard-library local_server were reviewed; no additional concrete defects found.

No commit or push was made.

## Documentation and 500-log correction addendum (2026-10-31)

Corrected the WP-V3-01 README instructions to launch the canonical service with python -m pharma_expert.api, with PHARMA_PORT as its port override, and documented the implemented 1–128 character [A-Za-z0-9._:-] request-ID grammar. The stdlib local_server --port command is identified as a compatibility command. Clarified that domain/application layers are transport-neutral while the FastAPI adapter uses pinned FastAPI, Pydantic, and Uvicorn dependencies. The generic request_failed log now includes request method, path, status 500, and monotonic duration sourced from request-scoped state; the regression test asserts these fields and confirms exception text remains absent. Verification for this addendum is recorded in reports/latest_task_report.md.

## Verification addendum (2026-10-31)

- README Prettier: PASS via node frontend/node_modules/prettier/bin/prettier.cjs --check README.md.
- Full backend pytest: PASS; 72 passed, 2 skipped, 105 subtests.
- Ruff format/lint: PASS; 36 files formatted and all checks passed.
- Strict Mypy: PASS; no issues in 26 source files.
- Full repository quality validator via backend venv: PASS; backend unittest 74 ran/2 skipped, frontend format/lint/typecheck/15 tests passed, no known Python or npm vulnerabilities. pip-audit emitted a cache permission warning.
- git diff --check: PASS; line-ending conversion notices only.
- Branch/HEAD: wp-3.2-runnable-skeleton / 040664b73f68ffd067c3a95bc53a3b50ccf22973; worktree remains uncommitted. No API process or listener remains.
- All 14 step dispositions remain CLOSED; the targeted documentation correction and 500-log field regression pass.

## Remediation and fresh verification (2026-11-01; historical status superseded below)

### Controlling specification and approval evidence

No exact owner-approved WP-3.2 specification or approval record was found in the authorized workspace or available local refs. Searches covered tracked repository docs/reports and work-package indexes, repository text for WP-3.2 identifiers, all local and remote Git refs, and the history/tree of `wp-3.2-fastapi-runtime`, `wp-3.2-runnable-skeleton`, and `main`. The WP-3.2 branch ref `wp-3.2-fastapi-runtime` and `main` both resolve to base commit `040664b73f68ffd067c3a95bc53a3b50ccf22973`; neither contains a separate WP-3.2 specification. `docs/work-packages` contains records only through WP-2.3. The 14-item list and exit-gate wording are present in this execution report/latest task report only; those are execution evidence and are not treated as controlling requirements. No substitute specification was created.

Accordingly, the 14 listed implementation items and lifecycle gate below are assessed against current implementation evidence only. This is not formal acceptance against approved requirements; every listed item remains technically evidenced as before, while formal closure is BLOCKED pending the controlling specification and approval/authority evidence.

### Current verification

Commands run from repository root unless stated otherwise:

| Command                                                                                                | Result                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `backend\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests` (from `backend`)             | PASS; 72 passed, 2 skipped, 105 subtests, 14.94s. The skips are existing POSIX permission-mode checks unavailable on Windows.                                                                                                                                                                                                                                                                                                 |
| `backend\.venv\Scripts\python.exe tools/quality_check.py` (from `backend`)                             | Did not execute: wrong relative path (`backend\tools\quality_check.py` does not exist). No repository files were changed by this failed invocation.                                                                                                                                                                                                                                                                           |
| `& 'D:\Molecule to Market\V.3\backend\.venv\Scripts\python.exe' tools/quality_check.py` (from root)    | PASS; exit 0. Ruff format: 36 files already formatted; Ruff lint clean; strict Mypy: 26 source files clean; unittest: 74 run, 2 skipped; Prettier configured target set clean; frontend ESLint/Oxlint and TypeScript clean; frontend Node tests: 15 passed, 0 failed/skipped; pip-audit no known vulnerabilities; npm audit found 0 vulnerabilities. pip-audit emitted a cache permission warning and continued successfully. |
| `git diff --check`                                                                                     | PASS, exit 0; only Git LF-to-CRLF working-copy notices.                                                                                                                                                                                                                                                                                                                                                                       |
| `wsl.exe --status`; `wsl.exe --list --quiet`; `wsl.exe -d docker-desktop --exec sh -lc 'uname -s; id'` | A Linux WSL distribution is reachable, but it is `docker-desktop`; the workspace path `/mnt/d/Molecule to Market/V.3` is absent. The permission tests were not run there. POSIX permission verification remains pending because this workspace is inaccessible from the available POSIX environment. No OS components or host configuration were changed.                                                                     |

The full backend quality command uses `unittest` and includes the new process test module (74 run, 2 skipped). The pytest suite separately reports 72 passed and 2 skipped; these totals are from separate test runners and must not be added together. The two subprocess lifecycle tests are included in unittest's 74-run total and the pytest 72-pass total. Earlier contradictory historical totals in this report remain historical; the counts above are the corrected current run.

The quality validator's Prettier target list passed unchanged. No current formatting failure was reproduced, so no broad reformat or report-only workaround was made. Frontend dependencies and Python dependencies were already available; no dependency installation or network setup was performed.

### Fresh evidence review and disposition

The existing implementation evidence covers each of the 14 report-listed items (entry point, settings, pre-bind validation, liveness/readiness, safe HTTP errors, request correlation, structured logs, API integration, real startup/health/error/stop/restart, and invalid-startup diagnosis) through source inspection, the passing focused API/configuration evidence retained above, and the current lifecycle test runs. The lifecycle exit gate also has current dynamic-port startup/readiness/health/error/restart/stop and no-listener-on-invalid-configuration evidence from the subprocess tests. These checks establish implementation behavior against the report's list only. They cannot establish that these are the approved 14 acceptance criteria or that an approved exit gate has been met.

Historical disposition at the time: **NOT CLOSED; NOT SAFE TO MERGE.** This was based on the then-available records and is superseded by the controlling scope and authority records now identified and the explicit task authorization documented in `docs/work-packages/WP-3.2-acceptance-and-integration-decision.md`. The two Windows-only POSIX permission skips remain a limitation but do not block the bounded foundation. The 14 rows remain an assessment framework and their prior `CLOSED` statuses are evidence assessments, not individually owner-approved requirements.

## Reconciliation and final integration (2026-11-01)

The controlling basis is `docs/work-packages/WP-3.2-approved-work-package-specification.md` and `docs/work-packages/WP-3.2-owner-approval-and-authority-record.md`, together with the active project authority delegation in `docs/DECISIONS.md` and the current task's explicit authorization to accept, integrate, merge, commit, and push without additional approval. The accepted scope is the foundational runnable and reproducibly testable skeleton and recorded exit gate. The 14-item list is an implementation-team assessment aid only. The 14 criterion evidence dispositions and acceptance rationale are recorded in `docs/work-packages/WP-3.2-acceptance-and-integration-decision.md`.

Fresh 2026-11-01 verification on the current WP-3.2 working tree: backend pytest exit 0 (72 passed, 2 skipped, 105 subtests); complete `backend/.venv/Scripts/python.exe tools/quality_check.py` exit 0 (Ruff format/lint, strict Mypy, unittest 74 run/2 skipped, frontend formatting/lint/typecheck, Node 15/15 tests, pip-audit and npm audit no known vulnerabilities). Two POSIX permission-mode tests skip on Windows; pip-audit reported a cache permission warning but completed successfully. These fresh results supersede contradictory earlier test totals while preserving them as historical records.

The formal decision records the exact in-scope file list and excludes the independent dirty WP-2.3 follow-up and `reports/latest_task_report.md`. Feature commit `dd8a82b953b86bce302cdddd8d2c52bb213ec9ce` was created on `wp-3.2-runnable-skeleton`; no-ff merge commit `3b2056f87942de8576302ee0d474ebafb8e186a3` integrates it into target `main`.

Post-merge backend pytest passed (72 passed, 2 skipped, 105 subtests). The one requested complete validator retry, `backend/.venv/Scripts/python.exe tools/quality_check.py`, passed on local `main` (exit 0): Ruff format (36 files), Ruff lint, strict Mypy (26 files), unittest (74 run, 2 skipped), frontend formatting/lint/typecheck, Node tests (15 passed), pip-audit (no known vulnerabilities), and npm audit (zero vulnerabilities). pip-audit emitted a cache permission warning. This successful retry supersedes the earlier post-merge transient PyPI HTTPS timeout.

Pushes succeeded without force. The decision/report commit is `511d6311437c6b8fbc1de2c5fe83b1be80130b30`; `origin/main` was confirmed at that SHA, and `origin/wp-3.2-runnable-skeleton` was confirmed at feature commit `dd8a82b953b86bce302cdddd8d2c52bb213ec9ce`. The unrelated dirty WP-2.3 document and latest task report remain unstaged and uncommitted.
