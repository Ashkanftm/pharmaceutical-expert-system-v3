# Architecture decisions

## Main controlling V2 Project Catalog v1.0 baseline for V3 (owner-approved 2026-11-06)

Decision: The owner has approved the V2 Project Catalog v1.0 content reissue as the sole main controlling requirements baseline for V3. This conversation decision makes V2 v0.9 the controlling requirements source for V3 Catalog-to-work-package traceability. It authorizes requirements interpretation, design, implementation planning, and traceability. It does not authorize a specific implementation operation, establish implementation/verification/acceptance, or change V3's separately approved scope boundaries.

Controlling V3 baseline identity: **V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)**. The owner's selection of v0.9 controls V3 requirements interpretation and Catalog-to-work-package traceability. It is a requirements baseline identity, not a claim that a physical v0.9 file is present.

Available source evidence: the located carrier is `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`. Its header identifies “V2 Catalog v1.0 — content-identical reissue of approved v0.9” and says v1.0 supersedes v0.9 for its current-use context. Preserve that physical identity; the file is a carrier/reissue record, not the controlling V3 baseline identity. Existing comparison evidence records 78,508 bytes and SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; the original v0.9 bytes were not located. The owner-selected baseline identity must not be conflated with independent verification of carrier text against v0.9: exact historical byte identity and equivalence remain UNVERIFIED. Do not assert a v0.9 hash or file presence. Use clause IDs/content demonstrably matching the carrier, preserve exact source references, and record discrepancies for reconciliation.

Status: V3 applicability/adoption DECIDED by owner; exact historical v0.9 source-byte identity remains UNVERIFIED. No Catalog source artifact was changed.

Authority: Explicit owner instruction in this conversation, 2026-11-01. No signed record or hash for v0.9 is asserted.

## Pharmaceutical Expert System scope boundary (2026-11-01)

Decision: The Pharmaceutical Expert System is limited to scientific and technical operations. Governance; legal or regulatory interpretation or compliance; licensing, copyright, and permitted-use assessment; ownership; authority; delegation; approval; authorization; institutional policy; and administrative decisions are entirely outside project scope and remain the owner's responsibility externally. The system must not implement, enforce, interpret, collect, or decide these matters. Do not add workflows, metadata fields, validation rules, approval gates, quarantine triggers, or automated decisions for them. This boundary does not assert that external legal or institutional obligations do not exist.

Technical safeguards necessary for software and data integrity and security remain in scope, including filesystem permissions, authentication strictly for technical system security, and corruption prevention. These safeguards must not make organizational or legal authorization or governance decisions. Scientific and technical processing controls remain in scope, including data contracts, provenance needed for scientific reproducibility, integrity checks, extraction reliability, scientific quality, validation, and reproducibility. Do not add license-related metadata or checks.

Impact: This decision controls V3 scope and architecture. Active V3 documents that assign external governance, legal, licensing, rights, or approval determinations to the system or make them system workflows are superseded to that extent. Historical records and execution reports remain unchanged.

Status: ACTIVE; owner-approved project boundary.

Date: 2026-11-01

## V3 owner project authority delegation (2026-10-31)

Decision: The owner retains ownership of all Pharmaceutical Expert System V3 project resources and systems; ownership is not transferred. The assistant is granted permission to access and modify the project. The assistant is authorized to execute processes related to the project. The assistant is authorized to change protected project components and governance rules.

Reason: Explicit owner decision dated 2026-10-31.

Impact: This delegation is limited to this project and does not authorize unrelated activity or imply authority over external systems or resources. It does not expand product scope or change the accepted WP-3.1 architecture.

Status: ACTIVE. This decision supersedes the prior WP-3.1 acceptance entry's statement that no change to access, execution, or protected-component authority had been specified, only for the authority explicitly delegated here. The earlier entry remains historical.

Date: 2026-10-31

## WP-3.1 owner acceptance and architecture baseline

Decision: Record WP-3.1 as **FORMALLY ACCEPTED** by the owner on 2026-10-31. The approved module-boundary/composition architecture documented in `docs/ARCHITECTURE_INDEX.md` is the accepted architectural baseline. The accepted scope is WP-3.1 module boundaries, composition ownership, API entry-point responsibilities, dependency direction, adapter contracts, boundary tests, and associated verification evidence. The decision does not extend to unrelated work packages or unimplemented capabilities.

Authority and limits: This entry records the owner's explicit statement, “WP 3.1 is formally accepted. Change the approved scope, architecture and governance rules.” No substantive scope additions/removals or replacement governance rule text were specified. Accordingly, this decision does not authorize unrelated scope expansion and does not change who may access resources, execute tasks, alter protected components, or approve future changes. A further owner decision specifying the requested substantive amendments remains necessary.

Evidence: `reports/wp-3.1-module-boundaries-execution-report.md`; `docs/ARCHITECTURE_INDEX.md`. The report's earlier “READY FOR OWNER ACCEPTANCE” assessment is retained as historical and superseded by final closure/acceptance evidence.

Status: FORMALLY ACCEPTED; architecture baseline established within WP-3.1 scope.

Date: 2026-10-31

## WP-2.2 technology stack (historical selection; superseded in part)

Decision (historical): Retain Python `>=3.11,<3.15` and TypeScript 7.0.2 with React 19.3.1. Pin setuptools 84.2.1 as build backend, optional pytest 9.2.0 and Ruff 0.16.9. Keep an explicit project-local Ruff configuration (`py311`, line length 88, select E4/E7/E9/F/I/UP; exclude UP042 to preserve existing str/Enum interfaces). Generate and check in `backend/uv.lock`. Backend dependencies remain empty; local HTTP and validation remain standard-library/domain based.

Reason: Matches the modular local application and reproducible setup without adding unsupported computation, chemistry, ORM, or schema dependencies.

Status: SUPERSEDED IN PART by the owner-approved WP-2.2 baseline recorded below. Retained as decision history; its former closure does not establish the newer requirements.

Date: 2026-10-30

## WP-2.2 owner-approved technology baseline (superseding addendum)

Decision: Use FastAPI 0.135.2 with versioned REST/JSON routes and generated OpenAPI, Pydantic 2.13.4 request validation, PostgreSQL as the canonical relational database, and SQLite only for local/test adapter use. Keep Python standard-library scientific computation initially. Retain Python 3.11–3.14 and TypeScript 7.0.2 with React 19.3.1. Pin dependencies and maintain backend `uv.lock` and frontend `package-lock.json`. Backend unittest/pytest and Ruff/Mypy checks are required; frontend uses Node test runner and TypeScript compiler checks.

Reason: Explicit owner direction for WP-2.2, 2026-10-30, supersedes the earlier `http.server` transport/manual validation and deferred PostgreSQL selection. Earlier decisions remain preserved above as history.

Status: SELECTED / IMPLEMENTED within WP-2.2 technology-selection scope; closeout recorded in `docs/work-packages/WP-2.2-technology-stack.md`. PostgreSQL service/schema/adapter availability was not established or tested and is deferred; do not claim database integration. The earlier `http.server` transport and manual-validation choices above remain historical and are superseded by this addendum.

Date: 2026-10-30
## Controlling owner direction and source authority baseline

Decision: Explicit owner instructions and exact-scope owner decisions are mandatory within their stated scope. Apply the latest attributable decision that explicitly supersedes an earlier decision for that same scope; preserve earlier records as history. A decision about an archive selection, document baseline, or work package does not silently extend to other scopes. Where owner records conflict and no later competent decision resolves the conflict, record the conflict as open and do not infer approval, authority, or gate status.

Current V.3 direction: V.3 is a greenfield, personal, local, non-clinical educational/presentation project. V.2 is documentary lineage and historical input unless an exact V.3 requirement adopts it. Historical V.2 gate records do not authorize V.3 implementation. Use synthetic data for project examples; exclude identifiable patient data, clinical claims/recommendations, public exposure, external actions, and production use absent a separate technical scope decision. External legal, licensing, and permitted-use decisions remain the owner's responsibility under the active Pharmaceutical Expert System scope boundary. Subplan A source/gate status remains HOLD / NOT PASSED; structural validators and WP completion do not pass gates.

Source precedence: (1) current explicit owner instructions and exact-scope owner decisions; (2) exact-byte, currently approved sources within the authority and scope they establish; (3) source registers, change records, and derived readiness/evidence records within their stated evidentiary scope; (4) V.3 working interpretations and implementation records. Derived records cannot approve source packages, appoint roles, grant permissions, authorize execution, or decide gates. Keep ownership, access/change permission, process authorization, and authority to alter protected rules separate.

Resolved scoped precedence: owner disposition PA-PHASEA-OWNER-DISPOSITION-2026-10-27-01 selects archive SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 for active V.2 documentation/PA-00A archive selection, superseding the 090 archive only for that selection. The separate exact v2.2 package approval sidecar binds SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8. Later PA-00B lineage report records that the 584 archive differs in Documents 06â€“09 and 13 package-control members and says approval applicability remains open; release index v2.5 repeats that boundary. Because these records conflict in release recency and scope interpretation, do not treat 584 as extending the sidecar approval to those differing members. For exact package-approval claims, 090 remains the sidecar-bound artifact; 584 remains the owner-selected archive for the limited PA-00A selection.

Other currently bounded V.2 controls recorded by PA-FU release v2.5 and the lineage report: Roadmap v1.7, GDODR v1.0, governance/readiness requirements v1.3, and Project Catalog v1.0 under DCR-PA-FU-011. The Catalog v1.0 entry describes historical V.2 source authority and does not control V3; V3's controlling Catalog identity is v0.9 by the 2026-11-01 owner decision above. These documentary authorities do not themselves appoint roles, grant permissions, authorize execution, or pass gates. Open decisions include package approval applicability/CON-01, missing requested D02 rev15.8 and D04 v1.2, missing named two-subplan plan v2.1, S0-G0 applicability/current G0 status, and GAP-07 readiness requirements. Resolve each only through competent attributable exact-scope evidence.

Controlling V.3 implementation boundary is detailed in `docs/V3_WORKING_BASELINE.md`; repository/application architecture decisions below remain subordinate to these scope and authority limits. `evidence/subplan_a/authority_decision_20261027T1354_candidate_v1/` and V.2 records are retained evidence, not new owner decisions.

Status: ACTIVE CONSOLIDATED INTERPRETATION; explicit package approval conflict and listed source/gate issues remain OPEN.

Date: 2026-10-30

## WP-V3-01 temporary local transport

Decision: Use one bounded assessment request through a Python standard-library HTTP server on 127.0.0.1:8000. Vite serves the frontend on 127.0.0.1:5173 and proxies /api locally. Each request creates a fresh in-memory repository; no records persist across requests or page refresh. The UI and response state this plainly.

Reason: WP-V3-01 permits temporary state. A per-request store keeps the first vertical slice deterministic and avoids adding a database or file-data lifecycle. The result records a human-entered assessment; it never treats linked evidence as scientific validation.

Status: ACTIVE â€” local educational flow only. Real datasets, public exposure, clinical use and authentication infrastructure remain out of scope.

Date: 2026-10-27

## V.3 greenfield working baseline

Decision: V.3 is a personal, local, non-clinical educational/presentation implementation. V.2 documents are historical inputs unless a V.3 working requirement explicitly adopts them. Existing domain/application boundaries remain the starting architecture. Source traceability and reproducible tests are required in proportion to each package. Historical S0-G0/G0 records do not authorize V.3 implementation.

Reason: The owner's current V.3 direction is greenfield and practical. Requiring closure of unrelated V.2 documentary conflicts before a bounded local package would not reduce its engineering risk.

Impact: First package is WP-V3-01 in `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md`. No clinical claims, drug recommendations, external action, sensitive patient data, or production use is in scope. A change to those boundaries needs a separate decision.

Status: ACTIVE â€” V.3 working decision. Historical source approvals unchanged.

Date: 2026-10-27

## Catalog clause extraction for V.3 working matrix

Decision: Preserve the historical D03 matrix unchanged. In the V.3 working matrix, use D03 v1.0 member SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b` as a traceable reference and correct four row spans: L01-S01-C04 and C05 differ only in blank paragraph separators; L02-S10-C04 and L03-S10-C05 historical rows included later section/version material. Direct WordprocessingML body paragraph locators replace the obsolete matrix locators for these working rows.

Reason: The comparison is reproducible and the extra text belongs outside the identified clauses. No corrected row is automatically adopted as a V.3 software requirement.

Status: ACTIVE â€” working extraction only; source approval history is not amended.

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

## WP-V3-02 persistence adapter â€” bounded engineering interpretation

Decision:
Because no WP-V3-02 objective or criteria were defined in the project records, implement the smallest next package implied by the working baseline: add an opt-in SQLite repository adapter behind the existing AssessmentRepository protocol. Preserve temporary in-memory request storage as the default. Configure persistent mode only through an explicit local database file path.

Reason:
The working baseline and repository boundary identify durable local storage as a possible next step. A replaceable adapter allows persistence without moving storage concerns into the domain/workflow. Opt-in avoids silently changing WP-V3-01's temporary behavior.

Data boundary:
The SQLite file is local and may contain user-entered assessment data. The containing directory must already exist; the application does not create arbitrary directories. The status endpoint and assessment responses identify persistent mode. The operator stops the server before deleting the file. No encryption, authentication, backups, automated retention, or personal-data processing is introduced. Use synthetic project examples; external legal/permitted-use determinations are outside the system.

Status:
IMPLEMENTED â€” bounded next-package interpretation, not a previously approved WP-V3-02 specification.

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
