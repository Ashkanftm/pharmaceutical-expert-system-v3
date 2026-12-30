# Architecture decisions

## Owner Decision — Primary Evidence Assessment for Project Workflows (2026-12-30)

Decision ID: OWNER-DECISION-2026-12-30-PRIMARY-EVIDENCE-ASSESSMENT.

Decision: Remove independent reviewer assignment, independent confirmation, independent sign-off, reviewer-availability waits, and independent-review artifacts as mandatory requirements from all active V3 workflows, audits, acceptance gates, and execution processes. The responsible assessor performs and documents a primary evidence assessment: inspect authoritative requirements and underlying evidence; evaluate relevance, completeness, consistency, and sufficiency; record rationale and gaps; assign accurate status; maintain traceability; and perform integrity checks. Do not claim independent review when none occurred.

Preserved requirements: Substantive technical architecture review, design verification/validation, scientific/technical checks, test execution/results, security/data-integrity verification, clinical-scope/safety checks, and required technical acceptance evidence remain when required. Preserve the adopted Main Execution Plan rev1.1 and all existing phase, work-package, and traceability identities. Where immutable source text combines technical work with independent sign-off, retain the technical activity and treat only the independent-person condition as superseded operationally.

Disposition: Immutable owner-approved sources and frozen snapshots are unchanged. Historical records remain historical evidence. This decision does not itself establish technical completion or acceptance.

Status: ACTIVE OWNER DECISION.
Date: 2026-12-30
## Owner Decision â€” V3 Clinical Decision Support Scope Expansion (2026-12-21)

Decision ID: `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`.

Decision: The owner authorizes V3 to support real pharmaceutical/clinical decision-support workflows, including actual patient records and identifiable information, patient-specific analysis, and medication-related/clinical recommendations to qualified healthcare professionals. Outputs are advisory and must preserve system output, professional review/assessment, professional final decision, and subsequent action as separate states. Synthetic data remains mandatory for demonstrations, development fixtures, automated testing, benchmarks, and other non-production evaluation datasets. Patient-specific information must remain distinct from synthetic data and general scientific knowledge and must not automatically become general scientific memory. Technical safeguards remain required. Legal, regulatory, licensing, ethical, and professional-governance determinations remain external and must not become software adjudication or automated authorization.

Supersession: This decision supersedes the previous blanket non-clinical, synthetic-only, no-identifiable-patient-data, and no-clinical-recommendation V3 restrictions only to the extent stated above. It preserves the adopted Main Execution Plan rev1.1's 22-phase structure and existing phase, WP, Subplan, and traceability identities. Catalog v1.0/D03 remains the requirements baseline; D02 rev15.13 remains architecture/technical direction; the adopted plan remains sequencing authority. It does not promote any implementation, verification, validation, compliance, or acceptance status.

Disposition: Controlled decision and initial impact register are recorded in `docs/OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md` and `docs/OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md`. Downstream technical specifications and WP acceptance/verification criteria remain to be reconciled. No real patient-data processing or clinical recommendation operation is enabled by this record alone.

Status: OWNER-APPROVED; controlled integration and downstream reconciliation in progress.

Date: 2026-12-21

## Owner-directed 92-domain registry succession (2026-12-02)

Decision ID: `OWNER-DECISION-2026-12-02-DOMAIN-REGISTRY-SUCCESSION`.

Decision: By explicit owner direction in the conversation dated 2026-12-02, â€œthe new 92-domain registry supersedes the historic 80-domain registry throughout the entire Pharmaceutical Expert System V3 project.â€ The 92-domain registry is the current intended supporting domain registry/inventory baseline, and the historic 80-domain registry is superseded for that baseline throughout V3.

Scope and precedence: This succession changes only the supporting domain registry/inventory baseline. V2 Project Catalog v1.0 remains the sole controlling V3 requirements baseline; D02 rev15.13 remains architecture and technical direction; D04 and the adopted Main Execution Plan retain their existing subject-specific authority. This decision does not change Catalog v1.0 or D02 source text or meaning, add â€œ92â€ to their requirements, or authorize implementation or changes to frozen evidence. Preserve exact source quotations, including Catalog v1.0 paragraph 240's separate-inventory wording, verbatim.

Status: ACTIVE OWNER-DIRECTED SUCCESSION; v1.1 is the active supporting-registry candidate under the owner-authorized recovery task dated 2026-12-26. Its controlled file and hash are recorded in `docs/DOMAIN_REGISTRY_92_CONTROLLED_SUCCESSOR_v1.1.md`; it does not amend Catalog v1.0 or D02. Row-level Catalog mapping and substantive semantic assessment remain pending, so O29/O30 and migration conformance are not closed. Under the 2026-12-30 primary evidence decision, no independent-person review gate applies. The predecessor's bytes and rows remain unavailable per the impact register.

Disposition and constraints: Record current 80 references as historical/source quotations, frozen evidence, or unresolved active derived references according to their context. Preserve the Phase 2 authorship freeze, Stage 1/Gate 1 state, Step 39 review materials, blocked sequence records, source Catalog/D02 documents, historical snapshots, and adopted plan artifact. O29/O30 and dependent design remain blocked pending the exact successor source and authorized requirement disposition/review. No technical architecture, runtime/application code, fixtures, validators, or tests are changed or authorized by this decision.

Evidence: Owner conversation direction dated 2026-12-02; `docs/DOMAIN_REGISTRY_SUCCESSION_IMPACT_REGISTER_2026-12-02.md`. The impact register documents source search limits, missing artifact identity, preserved quotation/freeze constraints, and required next evidence.

Date: 2026-12-02

## Owner confirmation: D02/D04 acceptance and specification workstream (2026-11-07)

Decision: By explicit owner instruction in the conversation dated 2026-11-07, D02 rev15.13 and D04 rev15.13 are OWNER APPROVED / ACCEPTED for V3 architecture and component responsibilities. The owner accepts the existing semantic traceability depth as sufficient for the current project baseline; do not expand or reopen semantic traceability for this technical-specification workstream. D03 Catalog v1.0 remains the requirements baseline and execution plan rev1.1 remains the sequencing authority.

Disposition: This owner confirmation supersedes any earlier active project status that described D02/D04 approval as pending or semantic-depth acceptance as open. It does not modify those source artifacts or erase historical QA statements. Technical specification completeness is now the active workstream. No software implementation is authorized by this decision.

Status: ACTIVE OWNER DECISION; architecture acceptance recorded; technical specifications in progress.

Date: 2026-11-07

## Superseded readiness disposition (historical, 2026-11-07)

Historical status at the time of this record: D02/D04 approval and semantic-depth sufficiency had not been confirmed. This text is superseded by the owner decision above dated 2026-11-07; it is not current approval status.

Execution disposition: The register and owner decision request created then are preserved as historical records; they are superseded by the technical specification register and owner acceptance above.

Evidence basis: D02 rev15.13 Ã‚Â§3 and `Document_02_rev15.13_OWNER_APPROVED_QA.json`; D04 Markdown control status and `Document_04_rev15.13_VERIFICATION.json`; row-level November 6 crosswalks referenced in the current register. This decision records current disposition; it does not alter controlled sources or claim a gate has passed.

Status: SUPERSEDED by owner confirmation; retained for audit history.

Date: 2026-11-07

## Owner adoption: V3 Main Execution Plan rev1.1 (2026-11-06)

Historical authority record for sequence adoption (2026-11-06): the owner adopted `docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx` as the MAIN, MAJOR, CONTROLLING EXECUTION PLAN for all project build sequencing and coordination. The adopted artifact is byte-identical to the adopted canonical carrier at `docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx`, 62,245 bytes, SHA-256 `ea008873ae2c142068852a6a3b3bc1a0de15d90286836b840f3c3e5e8929d93e`. See `docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md`. No separate signature is asserted.

Scope: single top-level sequence/coordination authority for phases, work packages, tasks, implementation sequencing, evidence, verification, and release. Precedence: Project Catalog v1.0/D03 alone controls requirements; D02 rev15.13 and D04 control architecture and component responsibilities and are OWNER APPROVED / ACCEPTED by confirmation dated 2026-11-07; the adopted plan controls sequencing only; root AGENTS.md controls the V3 boundary. It cannot override requirements/design/status/boundaries or invent technical decisions. The D04 source artifact retains its historical pending-approval wording; owner approval was subsequently confirmed on 2026-11-07 and is recorded in the active decision above. Existing semantic traceability depth is accepted as sufficient by owner confirmation dated 2026-11-07. Unresolved technical/design gates block dependent implementation. This adoption is not implementation authorization/evidence, runtime verification, scientific validation, regulatory compliance, acceptance, or project completion. `docs/EXECUTION_PLAN.md` and prior generated plan files are historical where they differ.

## Main controlling V2 Project Catalog v1.0 baseline for V3 (owner-approved 2026-11-06)

Decision: The owner has approved the V2 Project Catalog v1.0 content reissue as the sole main controlling requirements baseline for V3. This decision makes the V2 Project Catalog v1.0 content reissue the sole controlling requirements baseline for V3. It authorizes requirements interpretation, design, implementation planning, and traceability. It does not authorize a specific implementation operation, establish implementation/verification/acceptance, or change V3's separately approved scope boundaries.

Controlling V3 baseline identity: **V2 Project Catalog v1.0 content reissue (owner-approved; main controlling baseline recorded 2026-11-06)**. The owner-selected v1.0 carrier controls V3 requirements interpretation and Catalog-to-work-package traceability. No claim is made about original Catalog v0.9 source bytes or equivalence.

Available source evidence: the located carrier is `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`. Its header identifies Ã¢â‚¬Å“V2 Catalog v1.0 Ã¢â‚¬â€ content-identical reissue of approved v0.9Ã¢â‚¬Â and says v1.0 supersedes v0.9 for its current-use context. Preserve that physical identity; the file is a carrier/reissue record, not the controlling V3 baseline identity. Existing comparison evidence records 78,508 bytes and SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; the original v0.9 bytes were not located. The owner-selected baseline identity must not be conflated with independent verification of carrier text against v0.9: exact historical byte identity and equivalence remain UNVERIFIED. Do not assert a v0.9 hash or file presence. Use clause IDs/content demonstrably matching the carrier, preserve exact source references, and record discrepancies for reconciliation.

Status: V3 applicability/adoption DECIDED by owner; exact historical v0.9 source-byte identity remains UNVERIFIED. No Catalog source artifact was changed.

Authority: Explicit owner instruction in this conversation, 2026-11-01. No signed record or hash for v0.9 is asserted.

## Superseded V3 scope boundary (2026-11-01)

Decision: The Pharmaceutical Expert System is limited to scientific and technical operations. Governance; legal or regulatory interpretation or compliance; licensing, copyright, and permitted-use assessment; ownership; authority; delegation; approval; authorization; institutional policy; and administrative decisions are entirely outside project scope and remain the owner's responsibility externally. The system must not implement, enforce, interpret, collect, or decide these matters. Do not add workflows, metadata fields, validation rules, approval gates, quarantine triggers, or automated decisions for them. This boundary does not assert that external legal or institutional obligations do not exist.

Technical safeguards necessary for software and data integrity and security remain in scope, including filesystem permissions, authentication strictly for technical system security, and corruption prevention. These safeguards must not make organizational or legal authorization or governance decisions. Scientific and technical processing controls remain in scope, including data contracts, provenance needed for scientific reproducibility, integrity checks, extraction reliability, scientific quality, validation, and reproducibility. Do not add license-related metadata or checks.

Impact: This decision controls V3 scope and architecture. Active V3 documents that assign external governance, legal, licensing, rights, or approval determinations to the system or make them system workflows are superseded to that extent. Historical records and execution reports remain unchanged.

Status: SUPERSEDED IN PART by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` dated 2026-12-21. The external legal/licensing/governance exclusion and technical-integrity/security requirements remain active; blanket non-clinical, synthetic-only, no-patient-data, and no-recommendation limits no longer define current scope. Preserve this entry as historical decision evidence.

Date: 2026-11-01

## V3 owner project authority delegation (2026-10-31)

Decision: The owner retains ownership of all Pharmaceutical Expert System V3 project resources and systems; ownership is not transferred. The assistant is granted permission to access and modify the project. The assistant is authorized to execute processes related to the project. The assistant is authorized to change protected project components and governance rules.

Reason: Explicit owner decision dated 2026-10-31.

Impact: This delegation is limited to this project and does not authorize unrelated activity or imply authority over external systems or resources. It does not expand product scope or change the accepted WP-3.1 architecture.

Status: ACTIVE. This decision supersedes the prior WP-3.1 acceptance entry's statement that no change to access, execution, or protected-component authority had been specified, only for the authority explicitly delegated here. The earlier entry remains historical.

Date: 2026-10-31

## WP-3.1 owner acceptance and architecture baseline

Decision: Record WP-3.1 as **FORMALLY ACCEPTED** by the owner on 2026-10-31. The approved module-boundary/composition architecture documented in `docs/ARCHITECTURE_INDEX.md` is the accepted architectural baseline. The accepted scope is WP-3.1 module boundaries, composition ownership, API entry-point responsibilities, dependency direction, adapter contracts, boundary tests, and associated verification evidence. The decision does not extend to unrelated work packages or unimplemented capabilities.

Authority and limits: This entry records the owner's explicit statement, Ã¢â‚¬Å“WP 3.1 is formally accepted. Change the approved scope, architecture and governance rules.Ã¢â‚¬Â No substantive scope additions/removals or replacement governance rule text were specified. Accordingly, this decision does not authorize unrelated scope expansion and does not change who may access resources, execute tasks, alter protected components, or approve future changes. A further owner decision specifying the requested substantive amendments remains necessary.

Evidence: `reports/wp-3.1-module-boundaries-execution-report.md`; `docs/ARCHITECTURE_INDEX.md`. The report's earlier Ã¢â‚¬Å“READY FOR OWNER ACCEPTANCEÃ¢â‚¬Â assessment is retained as historical and superseded by final closure/acceptance evidence.

Status: FORMALLY ACCEPTED; architecture baseline established within WP-3.1 scope.

Date: 2026-10-31

## WP-2.2 technology stack (historical selection; superseded in part)

Decision (historical): Retain Python `>=3.11,<3.15` and TypeScript 7.0.2 with React 19.3.1. Pin setuptools 84.2.1 as build backend, optional pytest 9.2.0 and Ruff 0.16.9. Keep an explicit project-local Ruff configuration (`py311`, line length 88, select E4/E7/E9/F/I/UP; exclude UP042 to preserve existing str/Enum interfaces). Generate and check in `backend/uv.lock`. Backend dependencies remain empty; local HTTP and validation remain standard-library/domain based.

Reason: Matches the modular local application and reproducible setup without adding unsupported computation, chemistry, ORM, or schema dependencies.

Status: SUPERSEDED IN PART by the owner-approved WP-2.2 baseline recorded below. Retained as decision history; its former closure does not establish the newer requirements.

Date: 2026-10-30

## WP-2.2 owner-approved technology baseline (superseding addendum)

Decision: Use FastAPI 0.135.2 with versioned REST/JSON routes and generated OpenAPI, Pydantic 2.13.4 request validation, PostgreSQL as the canonical relational database, and SQLite only for local/test adapter use. Keep Python standard-library scientific computation initially. Retain Python 3.11Ã¢â‚¬â€œ3.14 and TypeScript 7.0.2 with React 19.3.1. Pin dependencies and maintain backend `uv.lock` and frontend `package-lock.json`. Backend unittest/pytest and Ruff/Mypy checks are required; frontend uses Node test runner and TypeScript compiler checks.

Reason: Explicit owner direction for WP-2.2, 2026-10-30, supersedes the earlier `http.server` transport/manual validation and deferred PostgreSQL selection. Earlier decisions remain preserved above as history.

Status: SELECTED / IMPLEMENTED within WP-2.2 technology-selection scope; closeout recorded in `docs/work-packages/WP-2.2-technology-stack.md`. PostgreSQL service/schema/adapter availability was not established or tested and is deferred; do not claim database integration. The earlier `http.server` transport and manual-validation choices above remain historical and are superseded by this addendum.

Date: 2026-10-30
## Controlling owner direction and source authority baseline

Decision: Explicit owner instructions and exact-scope owner decisions are mandatory within their stated scope. Apply the latest attributable decision that explicitly supersedes an earlier decision for that same scope; preserve earlier records as history. A decision about an archive selection, document baseline, or work package does not silently extend to other scopes. Where owner records conflict and no later competent decision resolves the conflict, record the conflict as open and do not infer approval, authority, or gate status.

Current V3 scope is governed by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` (2026-12-21), recorded above. Earlier non-clinical/patient-data restrictions in this summary are superseded to that extent. Existing code is not yet clinically capable or safe for real patient-data processing. V.2 remains documentary lineage and historical input unless an exact V3 requirement adopts it. Synthetic datasets remain required for development, demos, tests, benchmarks, and non-production evaluation. External legal, licensing, and permitted-use determinations remain the owner's responsibility. Subplan A source/gate status remains HOLD / NOT PASSED; structural validators and WP completion do not pass gates.

Source precedence: (1) current explicit owner instructions and exact-scope owner decisions; (2) exact-byte, currently approved sources within the authority and scope they establish; (3) source registers, change records, and derived readiness/evidence records within their stated evidentiary scope; (4) V.3 working interpretations and implementation records. Derived records cannot approve source packages, appoint roles, grant permissions, authorize execution, or decide gates. Keep ownership, access/change permission, process authorization, and authority to alter protected rules separate.

Resolved scoped precedence: owner disposition PA-PHASEA-OWNER-DISPOSITION-2026-10-27-01 selects archive SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 for active V.2 documentation/PA-00A archive selection, superseding the 090 archive only for that selection. The separate exact v2.2 package approval sidecar binds SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8. Later PA-00B lineage report records that the 584 archive differs in Documents 06ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“09 and 13 package-control members and says approval applicability remains open; release index v2.5 repeats that boundary. Because these records conflict in release recency and scope interpretation, do not treat 584 as extending the sidecar approval to those differing members. For exact package-approval claims, 090 remains the sidecar-bound artifact; 584 remains the owner-selected archive for the limited PA-00A selection.

Other currently bounded V.2 controls recorded by PA-FU release v2.5 and the lineage report: Roadmap v1.7, GDODR v1.0, governance/readiness requirements v1.3, and Project Catalog v1.0 under DCR-PA-FU-011. The Catalog v1.0 entry describes historical V.2 source authority and does not control V3; V3's controlling Catalog identity is v0.9 by the 2026-11-01 owner decision above. These documentary authorities do not themselves appoint roles, grant permissions, authorize execution, or pass gates. Open decisions include package approval applicability/CON-01, missing requested D02 rev15.8 and D04 v1.2, missing named two-subplan plan v2.1, S0-G0 applicability/current G0 status, and GAP-07 readiness requirements. Resolve each only through competent attributable exact-scope evidence.

Controlling V.3 implementation boundary is detailed in `docs/V3_WORKING_BASELINE.md`; repository/application architecture decisions below remain subordinate to these scope and authority limits. `evidence/subplan_a/authority_decision_20261027T1354_candidate_v1/` and the retained owner-approved V.2 source-package carriers remain documentary evidence, not new owner decisions. Superseded V.2 reports, change-control copies and archival paperwork were removed from the active repository tree under the Software Execution First direct-impact rule; the controlling V3 source copies and owner decisions remain preserved.

Status: ACTIVE CONSOLIDATED INTERPRETATION; explicit package approval conflict and listed source/gate issues remain OPEN.

Date: 2026-10-30

## WP-V3-01 temporary local transport

Decision: Use one bounded assessment request through a Python standard-library HTTP server on 127.0.0.1:8000. Vite serves the frontend on 127.0.0.1:5173 and proxies /api locally. Each request creates a fresh in-memory repository; no records persist across requests or page refresh. The UI and response state this plainly.

Reason: WP-V3-01 permits temporary state. A per-request store keeps the first vertical slice deterministic and avoids adding a database or file-data lifecycle. The result records a human-entered assessment; it never treats linked evidence as scientific validation.

Status: HISTORICAL â€” local educational flow only. Real datasets and clinical-use prohibitions were superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; this WP-V3-01 flow remains a demo capability and is not thereby clinically ready.

Date: 2026-10-27

## V.3 greenfield working baseline

Decision (historical): V.3 was a personal, local, non-clinical educational/presentation implementation. This scope statement is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` dated 2026-12-21. V.2 documents remain historical inputs unless a V3 working requirement explicitly adopts them. Existing domain/application boundaries remain the starting architecture. Source traceability and reproducible tests are required in proportion to each package. Historical S0-G0/G0 records do not authorize V3 implementation.

Reason: The owner's current V.3 direction is greenfield and practical. Requiring closure of unrelated V.2 documentary conflicts before a bounded local package would not reduce its engineering risk.

Impact (historical): First package is WP-V3-01 in `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md`. Its original limits on clinical recommendations and sensitive patient data were superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; this does not promote the package's implementation or readiness.

Status: SUPERSEDED IN SCOPE by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` dated 2026-12-21; retained as historical decision evidence. Historical source approvals unchanged.

Date: 2026-10-27

## Catalog clause extraction for V.3 working matrix

Decision: Preserve the historical D03 matrix unchanged. In the V.3 working matrix, use D03 v1.0 member SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b` as a traceable reference and correct four row spans: L01-S01-C04 and C05 differ only in blank paragraph separators; L02-S10-C04 and L03-S10-C05 historical rows included later section/version material. Direct WordprocessingML body paragraph locators replace the obsolete matrix locators for these working rows.

Reason: The comparison is reproducible and the extra text belongs outside the identified clauses. No corrected row is automatically adopted as a V.3 software requirement.

Status: ACTIVE ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â working extraction only; source approval history is not amended.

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


## WP-A06 PDF parser security advisory remediation

Decision:
Upgrade the existing exact pypdf runtime dependency from 6.21.4 to 7.4.2, regenerate the locked uv environment and hashed audit export, and retain parser version in each source provenance record.

Reason:
pip-audit identified GHSA-vxwm-8m4v-3m2w for pypdf 6.21.4; its listed fixed version is 7.2.0. Version 7.4.2 was available and its parser compatibility tests passed.

Impact:
Newly ingested PDFs identify parser version pypdf-7.4.2-layout-v1 in existing provenance fields. Existing persisted page/chunk records and the full-book checkpoint remain untouched and retain their prior parser version. No offset migration or equivalence claim is made.

Status:
IMPLEMENTED; backend PDF/parser tests, full backend suite, static checks and dependency audit passed. Phase 5 remains open.

Date:
2026-12-25
