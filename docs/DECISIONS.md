# Architecture decisions

## WP-V3-01 temporary local transport

Decision: Use one bounded assessment request through a Python standard-library HTTP server on 127.0.0.1:8000. Vite serves the frontend on 127.0.0.1:5173 and proxies /api locally. Each request creates a fresh in-memory repository; no records persist across requests or page refresh. The UI and response state this plainly.

Reason: WP-V3-01 permits temporary state. A per-request store keeps the first vertical slice deterministic and avoids adding a database or file-data lifecycle. The result records a human-entered assessment; it never treats linked evidence as scientific validation.

Status: ACTIVE — local educational flow only. Real datasets, public exposure, clinical use and authentication infrastructure remain out of scope.

Date: 2026-10-27

## V.3 greenfield working baseline

Decision: V.3 is a personal, local, non-clinical educational/presentation implementation. V.2 documents are historical inputs unless a V.3 working requirement explicitly adopts them. Existing domain/application boundaries remain the starting architecture. Source traceability and reproducible tests are required in proportion to each package. Historical S0-G0/G0 records do not authorize V.3 implementation.

Reason: The owner's current V.3 direction is greenfield and practical. Requiring closure of unrelated V.2 documentary conflicts before a bounded local package would not reduce its engineering risk.

Impact: First package is WP-V3-01 in `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md`. No clinical claims, drug recommendations, external action, sensitive patient data, or production use is in scope. A change to those boundaries needs a separate decision.

Status: ACTIVE — V.3 working decision. Historical source approvals unchanged.

Date: 2026-10-27

## Catalog clause extraction for V.3 working matrix

Decision: Preserve the historical D03 matrix unchanged. In the V.3 working matrix, use D03 v1.0 member SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b` as a traceable reference and correct four row spans: L01-S01-C04 and C05 differ only in blank paragraph separators; L02-S10-C04 and L03-S10-C05 historical rows included later section/version material. Direct WordprocessingML body paragraph locators replace the obsolete matrix locators for these working rows.

Reason: The comparison is reproducible and the extra text belongs outside the identified clauses. No corrected row is automatically adopted as a V.3 software requirement.

Status: ACTIVE — working extraction only; source approval history is not amended.

Date: 2026-10-27

## Evidence-linked assessment boundary

Decision:
Keep Evidence, Claim, Assessment, Provenance, Uncertainty, and EvidenceConflict as explicit records. An assessment references only evidence already linked to its claim. Claim review status remains independent from assessment outcome.

Reason:
The separation preserves traceability and prevents a workflow status from being mistaken for a scientific or clinical conclusion.

Impact:
Adapters must supply explicit evidence links, provenance, outcome, uncertainty, and rationale. No automatic clinical or scientific inference occurs in the domain or application layers.

Status:
ACTIVE

Supersedes:
None

Date:
2026-10-27

## WP-V3-02 persistence adapter — bounded engineering interpretation

Decision:
Because no WP-V3-02 objective or criteria were defined in the project records, implement the smallest next package implied by the working baseline: add an opt-in SQLite repository adapter behind the existing AssessmentRepository protocol. Preserve temporary in-memory request storage as the default. Configure persistent mode only through an explicit local database file path.

Reason:
The working baseline and repository boundary identify durable local storage as a possible next step. A replaceable adapter allows persistence without moving storage concerns into the domain/workflow. Opt-in avoids silently changing WP-V3-01's temporary behavior.

Data boundary:
The SQLite file is local and may contain user-entered assessment data. The containing directory must already exist; the application does not create arbitrary directories. The status endpoint and assessment responses identify persistent mode. The operator stops the server before deleting the file. No encryption, authentication, backups, automated retention, or personal-data processing is introduced. Synthetic or rights-cleared data only.

Status:
IMPLEMENTED — bounded next-package interpretation, not a previously approved WP-V3-02 specification.

Date:
2026-10-27

## Repository boundary

Decision:
Application use cases depend on an `AssessmentRepository` protocol. The initial in-memory implementation is a replaceable adapter.

Reason:
This keeps persistence details out of domain rules and allows durable storage to be added without changing assessment semantics.

Impact:
The current process loses records on restart. Future persistence adapters must preserve uniqueness and lookup behavior.

Status:
ACTIVE

Supersedes:
None

Date:
2026-10-27

## WP-V3-03 SQLite schema primary-key validation

Decision:
Reject existing package tables unless `id` is the sole primary-key column. Composite keys are incompatible with repository identifier semantics and the WP-V3-02 schema acceptance criterion.

Reason:
SQLite reports primary-key membership per column; checking only the set of columns included `id` and accidentally accepted a composite key.

Status:
IMPLEMENTED; regression test added. Backend execution remains unverified in this environment because no runnable Python interpreter is available.

Date:
2026-10-27
