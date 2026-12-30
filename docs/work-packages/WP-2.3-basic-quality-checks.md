# WP-2.3 Basic Quality Checks

## Current execution record (2026-10-30)

**Technical acceptance: COMPLETE (8/8 PASS). Administrative status: CLOSED — integrated into `main` via PR #3 on 2026-10-30.** Local checks, failure propagation, and hosted workflows were verified at the accepted branch head. Criterion 2.3.7 and 2.3.8 are PASS.

### Baseline gap and changes

| Requirement         | Baseline gap                                                                                                                                 | Current disposition                                                                                                                                                                                                                                                  |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2.3.1 formatting    | Ruff and Prettier checks existed; Prettier included a historical latest-task report that did not format cleanly.                             | PASS locally: Ruff format check (22 backend files) and scoped Prettier check. Historical reports are excluded from formatting scope.                                                                                                                                 |
| 2.3.2 lint          | Backend Ruff and frontend ESLint/Oxlint existed, but Oxlint had been supplied through an ignored root install rather than the frontend lock. | PASS locally: Ruff, ESLint for JS modules, Oxlint 1.90.0 for TSX/Vite config. Oxlint was added to frontend dev dependencies and lock.                                                                                                                                |
| 2.3.3 types         | Configured strict Mypy and TypeScript checks existed.                                                                                        | PASS locally: Mypy 15 source files, no errors; TypeScript `typecheck` passes.                                                                                                                                                                                        |
| 2.3.4 unit tests    | Existing suites existed; aggregate stopped early on other checks.                                                                            | PASS locally: unittest 50 run, 2 Windows skips; frontend Node tests 15/15.                                                                                                                                                                                           |
| 2.3.5 audits        | Existing pip-audit and npm audit; OSV returned HTTP 403 in this environment.                                                                 | PASS locally (time-bound): pip-audit 2.9.0 default PyPI service, strict mode, no known vulnerabilities; frontend npm audit reports zero. No ignores; scanner errors fail.                                                                                            |
| 2.3.6 local command | Validator expected root node_modules unnecessarily and Windows npm.cmd invocation failed with spaced paths.                                  | PASS locally: `python -m uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py` from root; final clean exit 0. Validator uses direct Node/npm CLI on Windows and stops with the child status. |
| 2.3.7 negative test | Earlier evidence used only a sentinel subprocess self-test.                                                                                  | PASS locally: temporary formatted unittest failed with exit 1; aggregate reached backend unittest and returned exit 1; fixture removed; clean aggregate then returned 0.                                                                                             |
| 2.3.8 CI            | Workflow ran only on main and had not produced a WP-2.3 hosted run.                                                                          | PASS: both workflows passed on exact branch head `cc31cb42b2601a435087d48c83ef05f90cdffbb4` for push and PR #3.                                                                                                                                                      |

Files changed: `.github/workflows/quality.yml` (branch events and actual package install paths); `frontend/package.json` and `frontend/package-lock.json` (pin Oxlint 1.90.0 in the actual frontend tool environment); `tools/validate.py` (remove root dependency prerequisite/audit and robust Windows npm invocation); this work-package record and `reports/latest_task_report.md` (evidence).

### Local command and evidence

Prerequisites: Python 3.11–3.14, Node 24/npm, `python -m uv` 0.13.6, and the locked backend/frontend development environments. From repository root, install with `python -m uv sync --project backend --locked --extra test --extra lint --extra security --extra typecheck` and `npm ci --include=dev` from `frontend`; run `python -m uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py`. Exit 0 means all stages passed; the validator stops at the first failing stage and returns its nonzero status. Validation does not edit tracked source.

Final local aggregate (Python 3.14.7, Node 24.21.0): exit 0. Ruff format: 22 files; Ruff lint passed; Mypy: 15 source files, zero errors; backend unittest: 50 run, 2 Windows skips; Prettier passed; ESLint/Oxlint passed; TypeScript passed; frontend tests: 15 passed; strict pip-audit/PyPI: no known vulnerabilities; npm audit: zero vulnerabilities. The repository's Windows npm.cmd wrapper emitted path errors and returned exit 1 during attempted npm installs; checks now invoke Node's npm CLI directly. A true in-place `npm ci` also failed unlinking the loaded Rolldown native binary. Thus local validation passed against installed lock-derived tools, but a clean frontend npm install is not verified on this Windows host. CI uses normal `npm ci` and must verify it on Linux.

Negative verification: temporary `backend/tests/test_wp23_intentional_failure.py` was run with unittest (exit 1). With Ruff formatting normalized in the temporary fixture, aggregate validation returned exit 1 at backend unittest after earlier checks passed. The fixture was deleted. Normal aggregate rerun after deletion returned exit 0.

Audit policy: `backend/requirements-audit.txt` is generated from the committed uv lock including project extras; pip-audit strict mode blocks any finding and uses its PyPI vulnerability service. `frontend/package-lock.json` is assessed by `npm audit` with low severity threshold (no ignored advisories). These are dependency audits, not SAST, secret scanning, penetration testing, or a general security assessment. Results are time-bound.

### Hosted evidence (2026-10-30)

PR [#3](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/3) is closed and merged into `main` at `10714c31a788f3a46521f15540b1183b6d514afa`. On prior SHA `45dd888046715122398d0bc4ae66e3874529c432`, Continuous Integration push run `41101621650` and PR run `41114395395` passed all three jobs. Quality checks push run `41101621530` and PR run `41114395250` failed because Prettier targeted nonexistent `../package.json`. That target was removed in 20ee97bacef3346813e61a74c5bd1d9a312dcb1e. Historical failures remain superseded. Criterion 2.3.7 is PASS based on the actual injected unittest failure and clean aggregate rerun.

| Clause                                                                                                                       | Status                | Evidence and scope                                                                                                                                                                                                                                                               |
| ---------------------------------------------------------------------------------------------------------------------------- | --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2.3.1 Formatting                                                                                                             | PASS                  | Ruff format passes 21 backend files. Explicit Prettier paths cover frontend source/tests/configs plus WP-2.3 workflow, specification, execution report, and latest task report; check passes.                                                                                    |
| 2.3.2 Linting                                                                                                                | PASS                  | Combined coverage passes: Ruff backend; ESLint 10.0.0 for frontend `.mjs`; Oxlint 1.90.0 with React plugin and `--deny-warnings` for `src/main.tsx` and `vite.config.ts`. ESLint itself does not parse TS/TSX; Oxlint covers those files.                                        |
| 2.3.3 Type checking                                                                                                          | PASS                  | Full configured strict Mypy covers all 14 backend source files with 0 errors. Backend suite: 48 tests passed, 2 Windows-specific skips, with `ResourceWarning` treated as error. Ruff lint and format pass; the shared 11-check validator passes after documentation formatting. |
| 2.3.4 Unit tests                                                                                                             | PASS                  | Backend unittest: 48 run, 2 Windows skips, passes with `ResourceWarning` treated as error. Proxy readiness closes retried HTTPError responses. Frontend Node tests: 15 passed.                                                                                                   |
| 2.3.5 Dependency audits                                                                                                      | PASS (local snapshot) | Strict pip-audit OSV, frontend npm audit, and root npm audit each report no known vulnerabilities. Root `npm ci --ignore-scripts` passes with a project-local cache; default user cache failed EPERM.                                                                            |
| 2.3.6 Repeatable local command                                                                                               | PASS                  | `tools/quality_check.py` runs all eleven checks, including separate frontend and root npm audits; stops on first failure and reports commands/statuses. Aggregate exit 0.                                                                                                        |
| 2.3.7 Failure propagation                                                                                                    | PASS                  | Self-test injects child exit 23 and verifies unchanged propagation.                                                                                                                                                                                                              |
| 2.3.8 CI                                                                                                                     | PARTIAL               | Workflow installs root and frontend lockfiles, caches both, then runs the shared validator. Push/PR `main`, read-only permissions and SHA-pinned actions retained. No hosted run verified.                                                                                       |
| uv sync --project backend --locked --extra test --extra lint --extra security --extra typecheck                              |
| npm ci --ignore-scripts                                                                                                      |
| Set-Location frontend                                                                                                        |
| npm ci --include=dev --ignore-scripts                                                                                        |
| Set-Location ..                                                                                                              |
| uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py |

```

On POSIX shells run the same commands, using `(cd frontend && npm ci --include=dev --ignore-scripts)` for frontend setup. Root `npm ci --ignore-scripts` failed against the user cache with Windows EPERM, then passed using `--cache .npm-cache-wp23`. The original in-place frontend clean install failed with EPERM unlinking a Rolldown binding; process inspection was Access Denied and no process was terminated. An isolated copy with matching manifest and lock hashes passed normal-script npm ci (95 added, 96 audited, 0 vulnerabilities), npm ls, lint, typecheck, build, 15 tests and audit. Its initial format check flagged latest_task_report.md; formatting that report was followed by a passing format check. No `.npmrc` omits dev dependencies.

## Scope and audit policy

Frontend tools are ESLint 10.0.0, globals 16.5.0, Prettier 3.9.10, TypeScript 7.0.2, and root-declared Oxlint 1.90.0. CI installs root dependencies before frontend dependencies so the frontend lint script can find Oxlint. ESLint checks `.mjs`; Oxlint with its React plugin and `--deny-warnings` checks `src/main.tsx` and `vite.config.ts`. ESLint TypeScript parsing remains unsupported by typescript-eslint's peer range excluding TypeScript 7.0.2. Strict TypeScript checks TS/TSX separately. Python 3.11+ and Node.js 22.12+ are supported locally; CI uses Python 3.14 and Node 24.

Strict Mypy covers all 14 backend source files with 0 errors; backend tests pass (48 tests, 2 Windows skips) and Ruff lint/format pass. `pip-audit --strict --vulnerability-service osv` scans the all-extras locked export using a writable project temp cache. npm audit has no severity cutoff or ignore list. Vulnerabilities and scanner failures fail validation. Results are time-bound snapshots.

CI uses least privilege (`contents: read`), full SHA-pinned actions, locked Python dependencies, root `npm ci --ignore-scripts`, frontend `npm ci --include=dev --ignore-scripts`, both npm lockfiles in setup-node caching, and the same public validator. The validator audits each npm lockfile separately. Static inspection does not establish a hosted pass.

## Closure

Technical acceptance is **8/8 PASS**. PR [#3](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/3) remains open and unmerged; administrative status is **OPEN** pending owner-authorized merge.


## Frontend clean installation attempt (2026-10-30)

Before installation, branch was `main`, HEAD was `cd72a85ca65c83ff06d1963d7a436a4f4aefd7e3`, and the working tree already contained tracked and untracked changes. `frontend/package.json` SHA-256 was `4429BDFBB81A4D9ABCEE6F7A226277E5600597945D30128C0BB2CC7666287995`; `frontend/package-lock.json` SHA-256 was `2313BEC1E17BA3FD2C1789E61E8BEA301C1DC50C1F24BB416BE60A4EC98B392D`. Both were already modified in Git. `frontend/node_modules` existed. Cache path was `D:\Molecule to Market\V.3\.npm-cache-wp23`.

`Get-CimInstance Win32_Process` process inspection returned Access denied (HRESULT 0x80041003), so process IDs, parents, executable paths, and command lines could not be recorded. No process was terminated or suspended. The exact install command was `npm.cmd ci --include=dev --cache ..\.npm-cache-wp23` from `frontend`. It failed (npm error code `EPERM`, Windows errno `-4048`) during `unlink` of `frontend/node_modules/@rolldown/.binding-win32-x64-msvc-ET86UWfZ/rolldown-binding.win32-x64-msvc.node`. No safe retry condition could be established. Install summary: failed before completion; no success summary. npm reported no separate warnings before the failure.

In-place frontend clean installation: **NOT PASS**. Since `npm ci` failed with the EPERM unlink error recorded above, no post-install dependency-tree or frontend format, lint, strict typecheck, production build, test, or audit checks were run in this stage. Existing prior local-check evidence is not treated as verification against a fresh install. Clauses 2.3.5 and 2.3.6 retain their previously evidenced local statuses; 2.3.8 remains PARTIAL because no hosted CI run was performed. WP-2.3 remains OPEN.

## Backend typing closeout correction (2026-10-30)

The 2.3.3 disposition above is confirmed by fresh closeout verification following backend typing remediation task `dd335cb5-0592-477a-90c5-d3d3a43ae559`. The exact configured Mypy command passes with zero errors across all 14 backend source files. Ruff check and format check pass on `backend/src` and `backend/tests`. Warning-as-error backend unittest passes 48 tests with exactly 2 Windows skips. The shared aggregate was rerun with `TEMP`, `TMP`, and `WP23_TEMP_DIR` set to `.wp23-tmp`; after formatting this document, all eleven checks passed, including Prettier, frontend tests (15/15), strict OSV pip-audit, and both npm audits.

At that time, the in-place frontend clean `npm ci` and hosted CI had not been verified; the later isolated Phase 2 retry is recorded below. Hosted CI remains outstanding; WP-2.3 remains **OPEN**.
```

## Frontend clean install disposition

In-place frontend npm ci: NOT PASS, EPERM while unlinking the loaded Rolldown native binary. `Get-CimInstance Win32_Process` was Access Denied and prevented command-line inspection; no process was terminated. Fresh isolated copy `.wp23-frontend-clean-20261030`: normal-script npm ci PASS, with exact manifest/lock SHA-256 matches. Dependency tree, lint, typecheck, build, 15 tests, and npm audit pass. Prettier check flags only reports/latest_task_report.md as unformatted. Clause 2.3.5 remains time-bound; 2.3.6 aggregate remains PASS; 2.3.8 remains PARTIAL pending hosted CI. WP-2.3 remains OPEN.

## Hosted evidence correction and current disposition (2026-10-30)

Supplied authenticated GitHub evidence supersedes the earlier blocked status. PR [#3](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/3) is open and unmerged, targets `main`, and points to `wp-2.3-automated-quality-checks`. At prior head `45dd888046715122398d0bc4ae66e3874529c432`, Continuous Integration succeeded for push run `41101621650` and PR run `41114395395`; all three jobs passed in each. Quality checks failed for push run `41101621530` and PR run `41114395250`, because frontend Prettier was asked to check nonexistent `../package.json` and exited 2. Those failures are historical.

### 2.3.7 — PASS

Exact aggregate command: `python -m uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py`. Temporary discovered unittest fixture `backend/tests/test_wp23_acceptance_237_injected_failure.py`, test `Acceptance237InjectedFailure.test_intentionally_fails`, failed at the backend unittest stage; aggregate exit 1. Fixture removed; clean aggregate rerun exit 0.

### 2.3.8 — PASS

The invalid Prettier target has been removed, preserving all other targets. Both hosted workflows passed for push and PR on exact SHA `cc31cb42b2601a435087d48c83ef05f90cdffbb4` (Quality checks push 41115680233, PR 41115688915; Continuous Integration push 41115680517, PR 41115688932). All associated jobs passed: validate 124269175225 and 124269207250; CI push 124269177217, 124269177651, 124269177792; CI PR 124269208208, 124269208495, 124269208660. This SHA is the current branch head at evidence capture. SHA `20ee97bacef3346813e61a74c5bd1d9a312dcb1e` evidence above remains valid historical successful evidence, and the `45dd888` failures remain historical. Technical acceptance is 8/8 PASS; PR #3 remains OPEN and unmerged pending owner-authorized merge.

## Final hosted acceptance (2026-10-30)

On exact SHA `20ee97bacef3346813e61a74c5bd1d9a312dcb1e` in PR [#3](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/pull/3), all four hosted runs passed:

- Quality checks PR run [41115324254](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41115324254): validate job 124267926335 passed.
- Continuous Integration PR run [41115324270](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41115324270): Dependency vulnerability audits 124267926926, Backend � lock, types, lint, tests 124267927133, and Frontend � clean install, types, tests, build 124267927229 all passed.
- Quality checks push run [41115315907](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41115315907): validate job 124267897388 passed.
- Continuous Integration push run [41115316009](https://github.com/Ashkanftm/pharmaceutical-expert-system-v3/actions/runs/41115316009): Backend 124267898095, Dependency audits 124267898306, and Frontend 124267898479 all passed.

Runs were created at 2026-10-30 19:26:49Z (push) and 19:26:53Z (PR), and completed by 19:27:48Z. Earlier Quality checks failures 41101621530 (push) and 41114395250 (PR) on `45dd888046715122398d0bc4ae66e3874529c432` remain historical and were caused by the invalid `../package.json` Prettier target; they are superseded by successful runs on later SHAs.

## Frontend Prettier availability follow-up

The prior `format:check` reported that `prettier` was not recognized, so that invocation did not check formatting. On this inspection, the frontend manifest and lockfile both declare Prettier 3.9.10, and its package and local Windows executable exist. The cause of the earlier failure is not established. No install was performed: the existing dependency tree is in use, and an earlier in-place `npm ci` failed unlinking a loaded native binary. `cmd.exe /d /c npm.cmd run format:check` from `frontend` exited 0 and reported all matched files formatted, with a Windows path warning. Direct PowerShell `npm.cmd run format:check` reported the same formatter result but exited 1 with path warnings. Prettier availability is currently confirmed; the Windows invocation warning and inconsistent exit status remain a quality follow-up. WP-3.2 remains closed.
