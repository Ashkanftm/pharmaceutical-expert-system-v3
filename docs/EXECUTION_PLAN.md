# Pharmaceutical Expert System V3 â€” execution plan

> **HISTORICAL PLAN SNAPSHOT — NOT THE CURRENT SEQUENCING AUTHORITY.** On 2026-11-06 the owner adopted the [V3 Authoritative Main Execution Plan rev1.1](controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx) as the single top-level sequence for all phases, work packages, tasks, implementation, evidence, verification, and release. See its [adoption and precedence record](controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md). Retain this file only as historical context; do not use its sequence where it differs.

> **Mandatory AI-agent instruction:** Read and obey the repository-root [AGENTS.md](../AGENTS.md) before planning or modifying this project.

**Purpose:** Operational sequence for the V3 execution team. This is an engineering plan, not a source-authority decision, formal gate approval, clinical validation, or production authorization.

**Working boundary:** Local, non-clinical educational/presentation software. Use synthetic data for project examples. Do not enter identifiable patient data, make clinical recommendations, or expose services beyond loopback by default. A future change to intended use, data sensitivity, external exposure, or consequential actions requires an explicit engineering decision before that work begins.

**System scope:** Follow the active **Pharmaceutical Expert System scope boundary (2026-11-01)** in [`DECISIONS.md`](DECISIONS.md). Governance, legal/regulatory interpretation/compliance, licensing/copyright/permitted-use assessment, ownership/authority/delegation/approval/authorization, institutional policy, and administrative decisions are owner responsibilities outside the system. Do not implement them as workflows, metadata, validation, gates, quarantine triggers, or automated decisions. This does not negate external obligations. Technical integrity/security and scientific provenance, quality, validation, and reproducibility controls remain in scope; no license-related metadata/checks are added.

**Catalog requirements baseline:** **V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)** controls V3 requirements interpretation and Catalog-to-work-package traceability; see [`DECISIONS.md`](DECISIONS.md). The available carrier is `03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`, labeled a content-identical reissue; its recorded SHA-256 and source path are in that decision. The original v0.9 bytes were not located, and equivalence is not independently verified. Treat the carrier as source evidence, not the V3 baseline identity. Adoption does not approve a specific implementation operation or change the separate V3 boundary above.

**Current evidence at plan creation (2026-10-27):** V3 has Python domain models/workflow/JSON API, in-memory and optional SQLite adapters, Python `unittest` tests in `backend/tests`, and a React/TypeScript frontend. `frontend/package.json` defines `npm run typecheck` and `npm run build`; README documents backend and local API/UI commands. Subplan A source coverage is **HOLD**: the historical V2 comparison reports 170/174 exact Catalog matches and four mismatches, while the four corresponding V3 working extraction rows are owner-approved corrections. Preserve the historical comparison and source records; do not treat it as pending V3 correction work or as independent V3 validation. The remaining 25 D02 topics, five open items, and D04 A-01 through A-17 with nine contracts and ten invariants remain tracked. The known CLI subprocess test failure is `test_invalid_database_cli_configuration_exits_cleanly`: expected exit 2, received 1 because the child could not import `pharma_expert.local_server`. Git has no commits and project files are untracked. Reconcile existing WP-V3-01/WP-V3-02 records and gaps with fresh checks before relying on them. The predecessor path `C:\Users\Ashkan\pharmaceutical-expert-system` exists (`Test-Path` succeeded), but a bounded read attempt returned access denied; contents and Git state are not verified. These are starting observations, not results of future work.

## Execution rules

**V3 work-package control:** The current V3 work-package plan controls execution. Current Phase A comprises WP-1.1 through WP-1.3 only; phase or category labels from other project versions do not define V3 structure. WP-1.1 is owner-reported complete with partial repository-evidence closure; WP-1.2 remains OPEN and proceeds gradually; WP-1.3 is provisional. Later Phase 1 and later work remain pending/not started unless the controlling V3 plan states otherwise. Earlier sequences and phase-labelled records in this document are historical evidence and reusable knowledge, not authorization or current V3 phase status.

Retain prior work and assess each relevant artifact or finding for provenance, applicability, scope and supporting evidence before integrating it into V3. Historical approvals do not transfer automatically, and historical evidence closes a current requirement only after verification against that requirement.

1. Keep V2 and the predecessor checkout read-only during recovery and comparison. Never copy a database or dataset until technical provenance, sensitivity, and retention handling are understood; external legal, ownership, and permitted-use determinations remain the owner's responsibility and are not system checks. Do not assume a PostgreSQL service, database, migrations, or rows exist.
2. Keep V3 loopback-only and non-clinical. Preserve current repository files and user data. Use temporary directories for test databases and synthetic fixtures.
3. Keep domain/application behavior independent of HTTP and storage. Preserve explicit evidence, provenance, claim links, assessment, uncertainty, and conflict semantics. A claim's review status is not an assessment finding.
4. A green command, checklist, or implementation package is engineering evidence only. Record formal owner/source approval separately; do not claim a formal gate PASS from engineering tests.
5. Record each step's actual command, exit code, environment/version, outcome, and unresolved limits in the relevant existing execution/acceptance record. Do not fabricate PASS results. Keep failures visible and actionable.
6. Retain open historical document conflicts as scoped open items. They do not block practical V3 work when the team records a concise V3 engineering decision with rationale, limits, and traceable evidence. Revisit if the decision changes intended use or security boundaries.

## Ordered execution sequence

### 0. Recover and inspect the earlier foundation (first execution action)

**Owner:** execution lead. **Dependency:** none. **Scope:** bounded read-only discovery only.

1. First action: perform a bounded read-only accessibility check of `C:\Users\Ashkan\pharmaceutical-expert-system`. Current check: `Test-Path -LiteralPath ... -PathType Container` succeeded, while a bounded `Get-Content -LiteralPath ... -Force | Select-Object -First 10` failed with access denied (exit 1). Record the actual environment and result. Use an already authorized read route if available; otherwise mark contents unavailable and continue with V3 evidence. Do not change Supervisor roots, permissions, or security controls to make it visible.
2. If readable, inventory filenames and Git status without changing files; identify the actual application roots, package manifests, Python/runtime requirements, tests, migration tool, and any data directories. Avoid dumping `.env`, credential files, connection strings, tokens, or database contents to logs.
3. Read relevant source and tests for: domain and repository boundaries; SQLAlchemy models/configuration; PostgreSQL usage and current schema; migration history `001` through `005` (including upgrade/downgrade behavior and dependencies); `EvidenceRelationship`; assessment creation/query behavior; accounting `PHASE2-002.1`; API/task execution and test harness. Confirm exact paths, revisions, migration state sources, and whether database services/files exist before drawing conclusions.
4. Inspect DB/service existence only with read-only metadata probes approved for that environment. Do not start, stop, migrate, repair, or query personal/proprietary rows. If schema metadata is needed, use an authorized empty/synthetic database or migration definitions. Record absence as unknown/not found within bounded scope, never as proof that no data exists elsewhere.

**Acceptance / deliverable:** concise source map with exact revision/path identities; migration dependency map for 001â€“005; summary of model/relationship/workflow/API/accounting behavior; test and runtime commands; DB/data existence status and scope; access limitations. Any unavailable material is explicitly marked unavailable. No predecessor or V2 files changed.

**Checklist:** [ ] path and read access checked first; [ ] source revision/status captured if readable; [ ] secrets excluded; [ ] migration/model/tests inspected if readable; [ ] no writes, service changes, or data imports; [ ] unknowns distinguished from absences.

### 1. Compare recovered assets with V3 by functional value

**Dependency:** Step 0. If predecessor is unavailable, compare only what evidence exists and proceed with V3-specific decisions; do not wait indefinitely.

1. Compare old and V3 models, APIs, tests, persistence schema, evidence/claim/assessment links, provenance, task execution, and accounting behavior against V3's local educational scope.
2. For each useful asset, choose **reuse** (compatible, understood, safe), **adapt** (valuable behavior with explicit V3 changes), **replace** (V3 behavior is simpler/safer), or **historical** (not relevant, not verified, or incompatible). Base the choice on functional and operational value, maintainability, testability, data boundaries, and migration riskâ€”not document status alone.
3. Treat SQLAlchemy/PostgreSQL/migrations and any historical data as candidate designs, not an automatic technology mandate. Compare with the existing Python repository protocol and SQLite adapter; select PostgreSQL only if concrete needs justify its operations and migration cost. Map every adopted legacy feature to V3 acceptance tests.
4. Check data rights before any dataset or record is copied. Prefer schema/code/test review and synthetic fixtures.

**Acceptance / deliverable:** a short V3-specific engineering decision, in the existing decision/memory location if durable, recording reuse/adapt/replace/historical choices, rationale, exact traceability, unresolved uncertainty, and selected persistence/migration direction. Record that source traceability is sufficient for the selected package, or record a practical bounded V3 decision that allows it to proceed. Do not treat this as source authority or a formal gate decision.

**Checklist:** [ ] actual assets compared; [ ] behavior verified against source/tests; [ ] each major asset dispositioned; [ ] persistence choice justified; [ ] data rights checked; [ ] Subplan A boundary recorded.

### 2. Diagnose Supervisor task result and exit-code handling (conditional)

**Dependency:** Steps 0â€“1 provide the relevant task/test harness; this step may run earlier if a concrete current failure is already observable. **Do not change Supervisor configuration.**

1. First reproduce a known successful task and a deliberately controlled failing task using harmless temporary test fixtures and the ordinary authorized Supervisor workflow. Capture the child process exit code, Supervisor task state/result, stdout/stderr, timeout/cancellation behavior, and cleanup. Never use real data or a destructive command as the failure fixture.
2. Compare reported task state with process exit status and observed output. If both success and failure are represented correctly, record evidence and do not change behavior.
3. If evidence shows a mismatch, make the smallest V3-contained task runner/test-harness correction available without changing Supervisor configuration, allowed roots, approvals, or security controls. Re-run both controlled cases plus timeout/cancellation if in-scope.
4. If the failure is in Supervisor itself or requires protected configuration, preserve the evidence and escalate for a separate owner decision; do not attempt a workaround that weakens controls.

**Acceptance / deliverable:** reproducible successful task is reported successful with exit 0; controlled failure is reported failed with nonzero exit; captured output and cancellation/timeout are not misreported; protections remain unchanged. If no fault is reproduced, deliver a no-change evidence record.

**Checklist:** [ ] ordinary workflow identified; [ ] safe success/failure fixtures; [ ] exit/result matched; [ ] conditional fix limited to V3 harness; [ ] current protections preserved.

### 3. Stabilize and verify the runnable V3 baseline

**Dependency:** Step 1 disposition; do not build broader features on an unexplained baseline. **Known commands:** from repository root unless noted. No dependency installation is implied; use already provisioned environments.

1. Record Python, Node, npm, Git versions and clean/dirty/untracked state. Review `.gitignore`, manifests/lockfiles, generated `frontend/dist`, `frontend/node_modules`, build caches, local DBs, reports, evidence, and secret-like files before deciding what belongs in a first commit. Do not print secret contents.
2. Reproduce the known CLI test failure with the documented suite and inspect the subprocess environment. Fix the test/harness import path so the child uses an absolute path derived from the repository, or otherwise make invocation independent of caller working directory. Preserve the CLI behavior under test; avoid adding runtime dependencies solely for test discovery.
3. Run backend tests from repository root with an explicit source path (PowerShell):

   ```powershell
   $env:PYTHONPATH = (Resolve-Path 'backend/src').Path
   python -m unittest discover -s backend/tests -v
   ```

   If the live-proxy test expects a running service, follow its test contract and report separately; do not silently count a skipped/externally dependent test as passed. The known suite includes a subprocess CLI test and WP-V3-02 database safety, rollback, persistence/restart, loopback, and validation cases.
4. Run frontend unit tests from `frontend/`: `node --test tests/*.test.mjs`; typecheck: `npm run typecheck`; production build/typecheck: `npm run build`. These scripts are present in `frontend/package.json`. Do not run `npm install` unless a later execution task explicitly authorizes dependency work.
5. Start API from repository root with `python -m pharma_expert.api.local_server --port 8000` and `$env:PYTHONPATH` as above. Start UI in another terminal from `frontend/`: `npm run dev -- --host 127.0.0.1 --port 5173 --strictPort`. Confirm loopback binds and `Invoke-RestMethod http://127.0.0.1:5173/api/status`. Stop only processes started for this check with Ctrl+C. Record port conflicts rather than killing unknown processes.
6. Perform the manual scenarios in `docs/WP_V3_01_MANUAL_ACCEPTANCE.md`: valid synthetic submission and displayed evidence/provenance/uncertainty/not-validated labels; required-field rejection; API-unavailable error and recovery. Record browser/version, actual outcomes, and observed failures in that checklist. HTTP/API checks do not substitute for browser observation.
7. Confirm persistent-mode behavior against `docs/WP_V3_02_LOCAL_PERSISTENCE.md`; specifically close the gap for rendered UI acceptance and POSIX-only permission behavior on a POSIX runner if available. Existing recorded test evidence may guide the check but is not a substitute for a fresh run.

**Acceptance / deliverable:** repeatable documented commands; all runnable backend and frontend tests/typecheck/build outcomes recorded; CLI child exits 2 cleanly for invalid DB path with useful message and no traceback; loopback API/proxy readiness verified; manual browser outcomes honestly filled. Known failure or unavailable platform/browser coverage remains a visible blocker, not a PASS.

**Checklist:** [ ] versions and state recorded; [ ] CLI import-path failure fixed and child verified; [ ] backend suite; [ ] frontend tests/typecheck/build; [ ] API/UI loopback check; [ ] WP-V3-01 scenarios actually observed; [ ] WP-V3-02 verification gap recorded.

### 4. Establish the initial Git commit

**Dependency:** Step 3 has a reviewable runnable state; can be prepared alongside it but commit only after review.

1. Review the entire staged candidate, including untracked files; inspect secret-like paths safely by name and targeted content checks that redact values. Confirm `.env*`, tokens, local DBs, generated artifacts, caches, `node_modules`, `dist`, temporary profiles, and personal/proprietary material are excluded or intentionally retained for a documented reason. Do not delete user data; unstage/exclude it.
2. Confirm the commit contains the intended source, tests, manifests/lockfiles, docs, and necessary traceability evidence only. Avoid claiming all untracked files are safe by default.
3. Create the initial baseline commit with a message that reflects the actual V3 baseline. Capture commit ID, staged file list, and the exact verification evidence bound to that commit.

**Acceptance / deliverable:** a reviewed initial Git commit, no secrets or accidental local/generated data, and reproducible test/build evidence tied to its exact ID. This repository baseline is engineering version control, not a formal approval or source-authority gate.

**Checklist:** [ ] staged paths reviewed; [ ] secret/data/artifact scope checked; [ ] tests correspond to staged tree; [ ] commit ID and file list recorded.

### 5. Durable persistence and evidence/claim/assessment relationships

**Dependency:** Steps 1, 3, and 4; persistence direction selected in Step 1. Existing V3 SQLite is already implemented. This step hardens/migrates the chosen design based on recovered evidence; it does not assume a rewrite.

1. Define invariants before schema work: unique IDs; evidence provenance retained; claims link only registered evidence; assessments reference one claim and only claim-linked evidence; conflict pairs reference assessed evidence; claim review state stays separate; atomic multi-record writes; deterministic serialization/time handling; explicit storage mode.
2. If adopting predecessor SQLAlchemy/PostgreSQL, map old migrations 001â€“005 to the V3 schema and explicitly review upgrade order, constraints, indexes, downgrade safety, idempotency, backup/restore, and data migration. Do not point migrations at a personal database. Implement the baseline against a disposable synthetic DB and prove both forward migration and rollback on disposable state. If retaining SQLite, establish an explicit versioned migration mechanism before schema evolution; do not treat fresh-create-only schema checks as a migration plan.
3. Design an explicit `EvidenceRelationship` representation only if its semantics add value beyond the current claim evidence IDs; define relationship types, direction, cardinality, provenance, and lifecycle with fixtures and acceptance criteria. Preserve a simple traceable path for existing records.
4. Add repository contract tests shared by in-memory and durable adapters: round trip, uniqueness, referential integrity, transaction rollback, concurrent distinct writes where supported, restart persistence, incompatible schema rejection without modifying existing data, and predictable errors.
5. Add API integration tests for validation, linked evidence restrictions, error status, loopback-only default, storage mode, process restart, and backward-compatible response behavior. Use temporary DBs and synthetic data.

**Acceptance / deliverable:** versioned schema/migrations and upgrade notes; tested repository and API contracts; relationship semantics documented by executable examples; reproducible fresh-install and upgrade/rollback on disposable synthetic DBs; no data import absent rights approval.

**Checklist:** [ ] invariants specified; [ ] adapter/dialect decision followed; [ ] migrations forward/reverse exercised on disposable DB; [ ] relationship semantics covered; [ ] integrity/rollback/restart/concurrency tests; [ ] no personal DB/data touched.

### 6. Security, auditability, provenance, deterministic workflow, API and UI slices

**Dependency:** Step 5's stable data model and migration baseline. Keep each change as a small vertical increment with a traceable requirement, tests, and visible UI/API behavior.

1. **Input and data validation:** define payload size/field limits, URI/date/timezone rules, allowed enums, unknown-field policy, encoding, and structured errors. Enforce the same essential rules at domain/API boundaries; test malformed, oversized, duplicated, and conflicting references.
2. **Security boundaries:** retain loopback-only binds; test host/origin handling and no unintended CORS or external action; document local DB location, filesystem permissions/platform limits, and explicit operator responsibility. Introduce authentication/authorization only if a separately decided exposure/use case requires it; never silently open network access.
3. **Audit and provenance:** define append-only or revisioned event behavior, actor/source attribution, timestamps, stable identifiers, correction history, and retention/deletion approach before claiming auditability. Ensure assessment result can be traced to exact claim, evidence, provenance, and software/rule version. Do not log secrets or unnecessary sensitive content.
4. **Deterministic workflow:** define allowed state transitions and invalid transition responses for evidence registration, claim review, assessment lifecycle, conflict capture, and corrections. Use injected clocks/IDs or equivalent deterministic test seams. Keep outcome human-entered unless a separately approved and validated feature changes that boundary.
5. **API vertical slice:** specify request/response examples and compatibility rules; implement one operation end-to-end with domain, repository, HTTP validation, error mapping, integration tests, and provenance-aware response.
6. **UI vertical slice:** render the same workflow with accessible labels/errors, source links, provenance, uncertainty/conflicts, storage mode, and clear non-clinical/unvalidated notice. Test empty/loading/success/invalid/unavailable states; keep browser acceptance distinct from source/type tests.
7. **Data validation/traceability:** use synthetic fixtures for project examples. Keep technical identity, scientific provenance, integrity, quality, and reproducibility controls in the system. Any legal, licensing, consent, contract, permitted-use, or compliance determination is external owner responsibility and must not become system metadata, validation, or a gate.

**Acceptance / deliverable:** one independently testable end-to-end slice per increment; updated API/UI examples; domain, repository, transport, and rendered acceptance evidence; audit/provenance claims limited to demonstrated behavior; no feature shown as scientific validation.

**Checklist:** [ ] requirement and traceability linked; [ ] deterministic tests; [ ] validation/security boundaries covered; [ ] provenance/audit chain demonstrated; [ ] UI error and accessibility states checked; [ ] acceptance evidence captured; [ ] scope and data rights preserved.

### 7. Expand pharmaceutical lifecycle capabilities incrementally

**Dependency:** Steps 5â€“6 and a specific user-valued workflow decision for each slice. Do not implement a broad lifecycle platform as one package. Candidate slices, ordered by confirmed use case, may include: source/evidence intake and curation; research/claim review; formulation or product-development records; quality/manufacturing evidence; regulatory-submission tracking; supply/market/accounting views. These are candidates only, not current requirements.

For every chosen slice: define actors and permitted actions; domain records and relationships; validated input/output and provenance; state transitions; synthetic test fixture; risks and data classification; migration/API/UI behavior; measurable acceptance. Separate factual records and workflow status from scientific, clinical, quality, regulatory, or financial conclusions. Add external integrations only after interface, security, rights, and failure behavior are decided and tested.

**Acceptance / deliverable:** each slice has a bounded objective, owner/actor, traceable domain/API/UI behavior, test evidence, migration/rollback note, and explicit out-of-scope statements. Defer any slice without a concrete need or safe evidence boundary.

**Checklist:** [ ] use case selected; [ ] data/rights and actors clear; [ ] records/state/relationships specified; [ ] tests and acceptance defined; [ ] release/rollback considered; [ ] no unsupported decision claims.

### 8. Performance, reliability, deployment, backup and recovery

**Dependency:** stable schema and at least one accepted end-to-end slice. This remains local-first until a separately decided deployment scope exists.

1. Establish representative synthetic workload and baseline measurements before tuning. Profile API latency, database growth, frontend load, and expected concurrency. Add indexes/queues/caching only against evidence and with deterministic failure semantics.
2. Add reliability tests for interrupted writes, disk full/unavailable storage, corrupt input/schema, concurrent requests, restart, graceful shutdown, and recoverable error messages. Preserve original data on failed migrations and rejected schemas.
3. Define supported runtime/OS, pinned/reproducible dependency process, configuration boundaries, local service startup/shutdown, logs without secrets, and health checks. Any deployment beyond loopback requires a separate threat model, access control, TLS/network decision, operational owner, and explicit approval before exposure.
4. Define backup/restore and recovery objectives before relying on persistence: consistent snapshots, encryption/access appropriate to data, retention, restore rehearsal, integrity checks, and recovery-point/restore-time evidence. Test on disposable copies; never overwrite the only copy. Define operator-controlled deletion/retention and migration rollback.

**Acceptance / deliverable:** measured baseline and justified targets; documented supported environment; reproducible operational procedures; successful restore rehearsal from a verified backup copy; failure/restart behavior tested; no public deployment without separate decision.

**Checklist:** [ ] workload measured; [ ] reliability/failure cases exercised; [ ] environment/configuration documented; [ ] backup integrity and restore verified on copy; [ ] recovery/retention owner defined; [ ] exposure remains within authorized boundary.

### 9. Release readiness

**Dependency:** selected release scope has completed applicable prior steps. Release readiness is a review of evidence, not a formal approval substitute.

1. Freeze the candidate commit and record environment, dependencies, migration version, configuration mode, and supported operating conditions. Confirm no credentials, personal data, or unreviewed generated files are included.
2. Run complete backend and frontend test suites, typecheck, build, migration checks, API integration checks, and relevant manual browser scenarios from a clean checkout. Record commands and exit codes; repeat failures after fixes.
3. Review technical security/privacy boundary, synthetic data, scientific provenance and audit limits, known issues, backup/restore, startup/shutdown, rollback/migration recovery, performance targets, and user-facing limitation text. Confirm error states do not misrepresent records or outcomes.
4. Produce a concise release evidence summary with PASS/FAIL/NOT VERIFIED per acceptance criterion and linked artifacts. Engineering acceptance and formal owner or regulatory approval are separate dispositions; do not imply clinical validation or production readiness without the applicable independent evidence and authorization.

**Acceptance / deliverable:** immutable candidate identity; complete command/result evidence; criterion-by-criterion status with open issues; rollback/recovery instructions; explicit engineering acceptance recommendation and separate approval status.

**Checklist:** [ ] clean candidate; [ ] full automated and applicable manual checks; [ ] migration/backup/recovery reviewed; [ ] security/data and claims reviewed; [ ] blockers and unknowns visible; [ ] approval status correctly separated.

## Prioritized roadmap

| Horizon | Work | Exit condition |
|---|---|---|
| **Now** | Step 0 bounded recovery/read-only review of the original foundation; Step 1 compare assets and record reuse/adapt/replace choices. Stabilize V3 tests and frontend (backend `unittest`, typecheck, build, applicable manual checks), fix the known subprocess import-path failure, and establish a reviewed initial Git baseline. Diagnose Supervisor exit-code reporting only if a concrete need remains after the ordinary test path is understood. | Foundation inspected or explicitly access-blocked; Subplan A HOLD and mismatches remain visible; V3 baseline commands have honest results; intended files reviewed before any commit. |
| **Next** | Steps 5-6: durable persistence and versioned migrations/relationships; security boundaries, provenance/audit semantics, deterministic workflow, and end-to-end API/UI slices. | Schema invariants and migration recovery demonstrated on disposable synthetic data; each vertical slice has traceable acceptance evidence. |
| **Later** | Steps 7-9: selected pharmaceutical lifecycle slices; performance/reliability and deployment procedures; backup/recovery; release-readiness checks. | Each capability has bounded value and evidence; recovery and deployment boundaries are demonstrated; engineering status remains distinct from formal approval. |

## Dependency and hold-point summary

`0 â†’ 1 â†’ 3 â†’ 4 â†’ 5 â†’ 6 â†’ 7 â†’ 8 â†’ 9`. Step 2 is conditional, may run once enough evidence exists, and never changes Supervisor configuration. A runnable baseline and either adequate source traceability or a recorded practical V3 decision are hold points before broader feature implementation. Minor legacy document conflicts alone are not a hold point for a V3-scoped increment. Rights review is a hold point before real-data use; a separate decision is a hold point before new security boundaries, external exposure, or clinical/consequential behavior.

## Risk, rollback, and evidence handling

- **Legacy checkout inaccessible:** record that the path exists but read access was denied; request/use an already authorized read route, and continue with V3-specific decisions marked provisional where legacy evidence is relevant. Do not alter access controls.
- **Legacy schema/data mismatch:** do not migrate or import in place. Map schema and run migration rehearsal on disposable copies; retain verified backups; require an owner decision for any data movement.
- **CLI/test/environment failure:** preserve output and exit code, isolate parent/child working directory and environment, correct test portability, rerun focused reproduction and full suite. Do not hide a failed test through exclusion.
- **Persistence/migration failure:** stop rollout; preserve original DB; restore only from a verified copy if authorized; test rollback on disposable data; document schema state before retry. Never overwrite the sole data copy.
- **Supervisor mismatch:** stop at the protected boundary if a configuration change is required. Keep current roots/approval/security protections and escalate with captured controlled-test evidence.
- **Rights/privacy uncertainty:** use synthetic fixtures and do not import the data until the rights, purpose, sensitivity, access, and retention decision is recorded.
- **Acceptance failure:** record FAIL or NOT VERIFIED with observed behavior, environment, and reproduction. Re-open only the affected step and dependent steps; do not infer PASS from API readiness, build success, documentary status, or prior reports.

Rollback for code changes is by reverting the relevant V3 commit after confirming no persisted schema/data consequence. Database rollback is a tested migration or restore to a verified copy, never deletion or mutation of an original legacy database. A release rollback plan must identify code/schema compatibility and who may execute it before deployment.



## Phase 1 — software foundation (2026-10-27)

**Status: NOT PASS (2026-10-27).** V3 retains its existing evidence, claims, assessments, workflow, SQLite adapter, and UI. Boundaries: `domain` owns validated records; `application` owns use cases and a protocol-only AI port; `api` owns HTTP/entry point; `infrastructure` owns configuration, logging, and storage; `frontend` owns UI. The old foundation was inspected read-only at its README and source-file inventory level; no legacy data or environment files were opened or imported.

Verification (Windows, Python 3.14.7; Node/npm from installed Node runtime): backend wheel install/build into a V3-local isolated target, `python -m unittest discover -s backend/tests -v` (**exit 0**, 48 tests, 2 platform skips), and focused `-k invalid_database_cli_configuration_exits_cleanly` subprocess check (**exit 0**). Frontend `npm.cmd ci` (**0**), `npm.cmd run typecheck` (**0**), `npm.cmd run build` (**0**), `npm.cmd test` (**0**, 15 tests). The full backend suite includes a self-starting loopback API + Vite proxy synthetic workflow and validation rejection. Direct `python`/`py` launchers were inaccessible and PowerShell blocks `npm.ps1`; verification used the available Python runtime at `C:\Users\Ashkan\pharmaceutical-expert-system\.venv\Scripts\python.exe` and `npm.cmd`. The runtime path was only executed as an interpreter; no old-project package was installed and no old data/config was read.

Package install built `pharma_expert-0.1.0-py3-none-any.whl` with no runtime dependencies. Startup smoke succeeded with the installed package on `PYTHONPATH` and printed a loopback URL plus temporary storage mode. `.gitignore` excludes caches, dependencies, build output, and egg metadata. Staging and the requested initial commit are blocked: Git cannot create `.git/index.lock` (`Permission denied`) because `.git` is mounted read-only in this workspace. No index/history change was made. The initial Git commit is an explicit Phase 1 acceptance item, so Phase 1 remains NOT PASS until a writable Git index is available and reviewed staged files are committed. These checks do not establish authentication, scientific validation, or clinical capability.
