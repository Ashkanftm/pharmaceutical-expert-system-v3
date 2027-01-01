# WP-V3-02 — Optional Local Persistence

**Status:** PARTIALLY VERIFIED

**Scope origin:** No WP-V3-02 package definition or roadmap criteria existed in the inspected repository. This bounded engineering interpretation adds opt-in SQLite persistence behind the existing repository interface and retains temporary in-memory mode as the default.

## Objective and boundaries

Persist existing evidence-linked assessment records through requests and service restarts without changing assessment semantics. Keep the API bound to loopback. Use synthetic demonstration data for project examples. External legal or permitted-use determinations remain the owner's responsibility and are not system functions. The operator chooses and manages the local database file. There is no encryption, authentication, backup/restore, automatic retention, deletion UI, or schema migration policy. Stop the service before manually deleting the selected DB file.

## Acceptance criteria

- P02-01: SQLite adapter round-trips evidence, claims, assessments, provenance, enums, timestamps, and conflicts through repository close/reopen.
- P02-02: Duplicate identifiers are rejected; invalid database parent path is rejected without creating directories.
- P02-03: API defaults to per-request temporary storage; explicit database configuration opts into persistence and reports the mode in status and assessment responses.
- P02-04: Multiple synthetic API submissions persist and are retrievable; API remains bound to loopback.
- P02-05: A failed multi-record request rolls back its partial writes.
- P02-06: WP-V3-01 backend, frontend request-helper, typecheck, build, and proxy regression checks pass.
- P02-07: Rendered UI identifies temporary versus persistent storage using API status and handles unavailable/malformed status without claiming a false mode. Rendered assessment includes claim, linked evidence/provenance, outcome, uncertainty, rationale, notices, and user-visible errors.
- P02-08: API process restart preserves persistent records; concurrent submissions remain distinct; invalid startup paths fail cleanly before binding.
- P02-09: Unrelated/corrupt existing databases are preserved, invalid path shapes rejected, storage failures use JSON 503.
- P02-10: Incompatible pre-existing table columns, primary keys, or assessment-to-claim foreign key are rejected before modification.
- P02-11: POSIX new files request mode 0600; existing permissions are unchanged.

## Verification record (2026-10-27)

### This task

- API status: `Invoke-WebRequest http://127.0.0.1:8000/api/status` returned 200 and `temporary_request_only`. This confirms the existing active API is in default temporary mode, not persistent mode.
- Frontend endpoint: `Invoke-WebRequest http://127.0.0.1:5173/` returned 200 and HTML. This is an HTTP check only.
- Isolated persistent acceptance test: `python -m unittest backend.tests.test_local_assessment.LocalAssessmentTests.test_persistent_api_process_restart_preserves_records_and_rolls_back_invalid_request -v` passed. It spawned a test API child on a dynamically selected loopback port with a database under `TemporaryDirectory`, checked persistent status, valid evidence-linked submission and provenance, invalid reference JSON 400 with rollback, stopped and restarted only the child on the same DB, then verified claim/evidence/assessment recovery. Test cleanup removed its child processes and temporary directory.
- Incompatible schema handling and default in-memory mode: covered in the backend suite. Storage unavailability response: existing test verifies JSON 503.
- Composite primary key regression test for WP-V3-03 passed in the full backend suite. POSIX permission tests skipped on Windows.
- Full backend suite passed: 44 tests, 2 skipped (POSIX-only), with `LIVE_PROXY_PASS frontend=200 status=200 assessment=200 missing_evidence=400`.
- Frontend tests: 15 passed. Typecheck and production build passed. `git diff --check` passed.

### Browser investigation and result

- Edge executable exists at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`; Edge and Chrome desktop processes exist. Their existence does not establish that this Supervisor session can inspect tabs or control a desktop browser. No Codex browser/computer-use automation tool or Playwright/Puppeteer frontend dependency was available.
- Current Edge root process inspected during this task had command line `msedge.exe --no-startup-window /prefetch:5`, with no target URL. The HKCU Edge Main and Edge policy registry queries returned no values. These observations do not establish who opened the reported `https://copilot.com/` page or why. Cause is inconclusive; no default browser settings were changed.
- One explicit local URL attempt used Edge with `--headless=new --disable-gpu --no-first-run --no-default-browser-check --user-data-dir=<unique temporary profile> --dump-dom http://127.0.0.1:5173/`. Exit code 0, stdout empty, stderr empty. It produced no DOM evidence or screenshot. The temporary profile was deleted. No repeated browser launch was attempted.
- Therefore browser-rendered P02-07 remains NOT VERIFIED. HTTP status and source/test inspection do not constitute rendered browser acceptance.

### Prior reported evidence

Earlier reports described 20 concurrent synthetic writes, process restart, storage mode, rollback, and adapter reopen checks. These historical results were not repeated except where explicitly stated above; they are not counted as current-task reruns.

## Lifecycle and remaining limits

On POSIX, new DB files are created with owner-only mode 0600; existing file permissions are not modified. The two platform-specific tests were skipped on Windows, so this behavior is unverified on POSIX. Windows ACL behavior was not inspected or changed. Retention duration, backup/restore, encryption/access, deletion UX, and migration policy remain owner decisions. Manual deletion remains: stop the API, then delete the chosen DB file.

WP-V3-02 is PARTIALLY VERIFIED. Remaining mandatory acceptance is rendered persistent-mode UI P02-07 (storage mode, valid result fields and notices, required validation, and service error state). An owner or environment with working interactive/browser automation must open the exact local URL, interact with the UI, record outcomes, and capture artifacts if available.
