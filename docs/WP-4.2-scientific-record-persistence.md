# WP-4.2 scientific record persistence

Status: **PARTIAL**. On 2026-12-30, CI ran PostgreSQL 17 integration tests with `PHARMA_TEST_POSTGRES_DSN` across Python 3.11, 3.12, 3.13, and 3.14.7: all six PostgreSQL integration tests passed in each matrix job, alongside 251 backend tests per runtime. This verifies the adapter's migration, typed round-trip, constraint, duplicate, rollback, and reopen behavior. Full application runtime composition and canonical persistence integration remain open; the local app remains on its configured SQLite/in-memory path. Engineering verification does not establish clinical readiness or a Catalog capability claim.

> **Historical-run note:** The detailed Windows and one-off Docker results below are preserved as historical evidence. Their statements that PostgreSQL was skipped describe those earlier runs and are superseded for CI verification by the 2026-12-30 PostgreSQL 17 matrix result above.

## Traceability and behavior

| Catalog clauses | Plan relationship | Observable behavior | Code and verification | Status |
|---|---|---|---|---|
| L01-S06-C01; L02-S03-C01..C05; L02-S04-C01..C04; L02-S05-C01; L03-S04-C01..C04 | Step 5.1..5.4 infrastructure; user-delegated WP-4.2 | Store/retrieve scientific records with stable IDs, typed values, provenance, explicit missingness, source versions, quality flags, and derived links; reject duplicate IDs and rollback failed transactions. | `backend/src/pharma_expert/infrastructure/sqlite_repository.py`; `backend/tests/test_sqlite_repository.py` round trips, duplicate, rollback and fresh migration cases | CI PostgreSQL 17 service: six integration tests passed in each Python 3.11–3.14.7 matrix job (run `52720336038`); this validates the adapter only. Application runtime composition remains open. SQLite adapter remains focused VERIFIED for local use. |

SQLite migration version 1 is idempotently initialized on fresh/empty databases and retains the pre-existing evidence/claim/assessment tables and their constraints. This is not a forward migration from unknown historical layouts; incompatible layouts remain rejected without modification.

The active execution plan organizes this work as Step 5; the delegated task calls it WP-4.2. That numbering difference is preserved. No change to the controlling plan is implied.

No licensing, permitted-use, ownership, or external governance fields are present. Patient-specific records remain gated until authentication/authorization, isolation, secure storage/transmission, audit, retention, provenance, and recovery safeguards are implemented and verified; this persistence adapter's tests do not establish that readiness.


PHARMA_POSTGRES_DSN is the explicit canonical repository construction input; compose_canonical_scientific_records does not change local app defaults. `psycopg[binary]==3.2.10` is pinned in backend dependencies and installed in `backend/.venv` (Python 3.14 wheel). Migration creates only pharma_expert schema, schema_version, and scientific_records; unknown/incomplete schemas are rejected. Both adapters use the neutral scientific-record codec. SQLite's persisted JSON is checked against the codec and the architecture test prohibits adapter-to-adapter imports.

Five PostgreSQL integration tests use `PHARMA_TEST_POSTGRES_DSN` and isolated unique schemas with cleanup. Docker Desktop engine reported version 29.8.0; `postgres:16-alpine` was pulled successfully (sha256:0cefaabd882e42bcb2a2fdf1f7a10e7c0c...). Live test container disposable `wp42-pg-*` container (generated unique suffix; exact name was not captured in command output) used loopback-only binding, tmpfs database directory, and no volume; it was removed and no `wp42-pg-` container remains. Focused integration: 5 passed. Full backend: 98 passed, 2 platform skips; 119 subtests passed. Ruff, Mypy, and `git diff --check` passed. Adapter separation remains enforced; both adapters import the neutral codec.

Current Windows run: focused scientific-record and SQLite tests passed 31 with two POSIX-only skips; full backend passed 93 with seven skips and 119 subtests. Five PostgreSQL integration tests were skipped without a test DSN in this run. Separately, the earlier WP-4.2 run recorded five PostgreSQL integration tests passed and the full backend at 98 passed, two platform skips, and 119 subtests. These are distinct runs; the earlier live result is historical report evidence and was not reproduced here. SQLite tests cover transaction rollback and repeated initialization with a retained assessment record; incompatible historical layouts are not migrated. Connections are closed after use, including setup failure; no injected failure test currently verifies closure specifically when `_connect()` setup fails.
