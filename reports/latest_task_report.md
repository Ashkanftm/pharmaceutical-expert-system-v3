# V3 Baseline Closure Report

## 1. Execution identity and target path

- `whoami` exit 0: `desktop-02lj9ep\ashkan`, the interactive Windows account. No separate sandbox account was observed.
- `$PSVersionTable` exit 0: PowerShell 5.1.26100.9711. `Get-Location` exit 0: `D:\Molecule to Market\V.3`. Target `Test-Path` exit 0: `True`.
- `git --version` exit 0: Git 2.55.0.windows.5. `node --version` exit 0: v24.21.0. `npm.cmd --version` printed 11.19.0 but exit 1, with two “The system cannot find the path specified” messages.
- Python discovery exit 0: `C:\Users\Ashkan\AppData\Local\Python\bin\python.exe`, Python 3.14.7.

## 2. Corrected inventory counts and artifact location

- Resolved target: `D:\Molecule to Market\V.3`. Recursive hidden-inclusive inventory: 1,195 files and 155 directories, including `.git`, `frontend/node_modules`, generated output, and ignored caches.
- Top-level entries: `.codex`, `.git`, `.phase1-check`, `.vite`, `backend`, `docs`, `evidence`, `frontend`, `reports`, `tools`, `.gitignore`, `README.md`. No `.env` file was identified; configuration filenames include `backend/pyproject.toml`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, and `frontend/vite.config.ts`. Secret contents were not read.
- Processes query (exit 0) found three Vite Node processes referencing the checkout: ports 65236, 49192, and 5173.
- Git root is this directory, branch `main`, no current commit. `git log -1 --oneline` exited 128 because no commit exists yet.
- Temporary candidate path list: ignored `.phase1-check/candidate-paths.txt`; reusable final evidence is this report.

## 3. Git write-access diagnosis

- `git rev-parse --show-toplevel`, `git status --short --branch`, and `git branch --show-current` exited 0. `.git` is a hidden directory; local config is non-bare and uses normal repository settings.
- Normal `git add` successfully wrote the index (exit 0), so the earlier `.git/index.lock` permission error did not reproduce in this interactive account. No Git internals or security settings were manipulated.
- `git restore --staged` exited 128 because `HEAD` does not exist, not because of permission denial.

## 4. Files staged and excluded

- Explicitly staged 147 reviewed baseline files: `.gitignore`, `README.md`, backend package/source/tests, frontend source/tests/lock/config, docs, tools, intentional evidence, and this report.
- Excluded `.git`, `node_modules`, `.phase1-check`, `.vite`, `backend/build`, Python caches, `frontend/dist`, `frontend/tsconfig.tsbuildinfo`, generated `backend/src/pharma_expert.egg-info`, and `reports/wp_v3_01_*.log`. Added `reports/*.log` to `.gitignore` to keep local runtime logs untracked.
- Staged name scan found no secrets, databases, virtual environments, dependency trees, build outputs, caches, or runtime logs.

## 5. Staged-diff review results

- `git diff --cached --check` first exited 2 for trailing spaces and extra EOF blank lines in 34 files. Whitespace-only normalization was applied to those candidate files; final staged check exited 0. No application behavior was changed by that normalization.
- Staged snapshot: 147 files, 10,801 insertions after whitespace cleanup. All entries are additions; no deletions. Credential pattern scan returned no matches (git grep exit 1).
- `.phase1-check/`, `.vite/`, `node_modules`, `dist`, build output, `tsconfig.tsbuildinfo`, egg-info, and runtime logs are excluded or ignored.

## 6. Commit hash and clean-tree result

- Commit command `git commit -m 'chore: establish V3 application foundation'` exited 128 before creating a commit. Git reported: `Author identity unknown`; `fatal: unable to auto-detect email address (got 'Ashkan@DESKTOP-02LJ9EP.(none)')`. No hash exists and the tree is not clean; the reviewed snapshot remains staged.

## 7. Verification commands, exit codes, test counts, and skips

- Documented backend command: `python -m unittest discover -s backend/tests -v` via discovered interpreter, exit 1: six import errors because `pharma_expert` was not installed/on the import path; one test passed. Re-run with `PYTHONPATH=backend/src`: exit 0, 48 tests passed, 2 skipped.
- `python -m pip wheel --no-deps ./backend --wheel-dir .phase1-check/wheels`: exit 0; wheel built.
- `npm.cmd run typecheck`, `npm.cmd run build`, `npm.cmd test`: each wrapper exit 1 after path error messages (typecheck/build/test actions themselves emitted results). Direct Node equivalents: TypeScript typecheck exit 0; Vite production build exit 0; `node --test tests/*.test.mjs` exit 0, 15 passed, 0 skipped.
- Startup/manual browser check: NOT VERIFIED in this closure; existing Vite processes were detected, but no clean startup/browser acceptance was performed.
- Fresh checkout equivalence: NOT VERIFIED; no isolated clean worktree was created.

## 8. Outstanding blockers`n`n- Git commit requires the owner-provided author name and email; no identity was inferred or configured.

- npm.cmd wrapper exits 1 despite reporting version and executing scripts; direct Node invocations succeeded.
- Backend tests require an explicit source path or package installation; the source-path run passed.
- No clean worktree startup/browser acceptance was performed.

## 9. Acceptance statuses

- Corrected read-only inventory: PASS.
- Git write access diagnosis: PASS for current interactive environment; prior denial not reproduced.
- Candidate review and staged snapshot: PASS.
- Initial commit and clean tree: NOT VERIFIED; author identity is not configured.
- Backend/frontend dependency, test, typecheck, build checks: PASS using the recorded successful commands; 2 backend tests skipped.
- Startup/fresh-checkout reproducibility: NOT VERIFIED.
- Phase 1 baseline closure: PARTIAL; staged snapshot and checks are ready, but commit identity is missing and fresh-checkout/startup verification is outstanding.

