# WP-4.1: Local Synthetic Evidence-and-Claim Integrity

## Authority and status

Requirements identity: **V2 Project Catalog v1.0 content reissue**, owner-approved as the controlling V3 requirements baseline on 2026-11-06. The carrier SHA-256 is `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; see `docs/DECISIONS.md`. The older v0.9 identity is not the active V3 baseline. Reuse the existing owner-accepted semantic-traceability work and its exact clause references; do not recreate or expand it for this bounded package.

Status: **PARTIAL**. The local synthetic API/UI slice is implemented and targeted tests passed within its bounded scope. This record reflects the original package execution context and does not establish full WP closure, broader Professor capability, or clinical readiness. Later WP-4.2 and WP-4.3 implementation/status must be read from their own current package records; this older WP-4.1 record does not gate or restate those packages. The current runtime remains subject to its separately documented persistence and security limitations.

## Clause scope and faithful interpretation

Assigned clauses: L01-S06-C01/C03/C04/C05/C06/C08; L02-S03-C01..C05 (technical integrity only); L02-S04-C01..C04; L03-S04-C01..C04; cross-cutting L02-S07-C04. The detailed source text and exact WordprocessingML paragraph locators remain in the CSV.

This slice keeps source evidence, claims, typed evidence-to-claim relationships, human-entered assessment/conclusion and status distinct. It retains provenance, optional version/digest/processing context, missing context, explicit uncertainty and conflicts. It records source/evidence lifecycle states and supersession references without deleting old records. Catalog relationship labels are provisional technical vocabulary because its examples are not approved glossary terms. The L02-S03-C05 work is technical integrity only; applicable legal/regulatory obligations remain external. Accurate reporting is enforced by returning/displaying recorded status and explicit nonvalidation/synthetic labels, without approval or governance workflows.

## Boundaries and non-goals

Package scope is limited to the original local synthetic educational/presentation example flow. It does not process identifiable patient data, generate clinical recommendations, or claim clinical validation, regulatory/GxP/GCP compliance, or professional competence. This bounded package scope is not the current whole-product boundary: `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` authorizes future advisory patient-specific CDSS capability, subject to technical reconciliation and qualified-professional review. No autonomous scientific reasoning, source-quality appraisal, retrieval, model/tool selection, orchestration or task planning is implemented by this package. No external provider is used. Legal, licensing, ownership, authority, delegation, institutional policy and external organizational approval decisions remain outside the software; technical system authentication and authorization remain in scope.

## Existing design and changes

Reused the integrated domain/workflow/API/SQLite/UI path. The pre-existing `scientific_records.py` remains a separate structural module; it was not duplicated or falsely treated as integrated reasoning. Domain additions are `EvidenceClaimRelationship`, provisional `EvidenceRelationshipType`, explicit evidence status/supersession, and optional source version/digest/processing context on existing provenance. The request API requires explicit typed relationships. Assessments remain human-entered. Legacy SQLite JSON is read with compatibility defaults; current DB schema itself was not migrated or changed.

Observable route: `/api/v1/assessments` accepts synthetic evidence (up to 10 records), a claim with explicit typed relationships, and a human assessment with uncertainty/rationale/conflict pairs. Response keeps record categories distinct, marks `synthetic_non_clinical` and `not_validated`, and the UI renders provenance, missing optional metadata, link type, evidence state, uncertainty, conflicts and rationale separately. The UI can submit two synthetic sources and retains a contradictory link; it makes no resolution.

Catalog conflict handling is limited to preserving the user-entered conflict pair/description and contradictory typed link. No contextual comparison of methods, populations, time, source quality or propositions is automated; conflict analysis remains human-entered assessment, and thus L02-S04-C02 is only partially realized. Evidence supersession is represented, but immutable append-only history, actor attribution and correction rationale are not yet implemented; L01-S06-C06/C08, L02-S03-C05 and L02-S04-C03 remain partial.

## Acceptance criteria and evidence

- Distinct evidence, claim, assessment and conclusion fields survive API/repository serialization.
- Each claim evidence reference has one explicit type and references a registered evidence record.
- Assessment references only linked evidence; conflicting support remains represented.
- Provenance identity and optional version/digest/processing context survive storage; absence stays absent.
- Uncertainty and rationale are human-entered; insufficient evidence remains inconclusive.
- Superseded/retracted/corrected evidence status and supersession reference preserve the old record.
- Report identifies synthetic/non-clinical and not-validated status and does not assert clinical/GxP/GCP compliance, approval, governance or autonomous appraisal.
- Focused backend tests, full backend suite, frontend unit tests, typecheck, build and lint outcomes are recorded in `reports/latest_task_report.md`.

## Code and tests

Code: `backend/src/pharma_expert/domain/models.py`, `application/assessment_workflow.py`, `api/assessment_api.py`, `api/app.py`, `api/local_assessment.py`, `infrastructure/sqlite_repository.py`; `frontend/src/assessmentPayload.mjs`, `frontend/src/main.tsx`. Tests: `backend/tests/test_assessment_workflow.py`, `test_assessment_api.py`, `test_local_assessment.py`, `test_sqlite_repository.py`, `test_composition.py`; `frontend/tests/assessmentPayload.test.mjs`.

## Step 5/6 dependency disposition

Step 5 subset: distinct records, referential checks, atomic request transaction, SQLite round trip/restart and deterministic serialization were exercised. The plan also requires an explicit versioned migration mechanism before schema evolution and canonical storage direction is PostgreSQL. These are unresolved and block full completion; no schema evolution, migration, or canonical-store substitution was attempted. Step 5 as a whole is not complete.

Step 6 subset: request validation, explicit relationship API, provenance response, deterministic injected workflow semantics, local loopback route, synthetic UI rendering and nonvalidation labels are implemented/tested. Append-only/revisioned audit history, full lifecycle transitions, browser observation/accessibility review and canonical provenance chain are not demonstrated. Step 6 as a whole is not complete.

## Risks and remaining work

The current UI does not collect source version/digest/processing metadata; these remain explicitly absent unless future input integration provides them. Evidence status and supersession are domain/storage capable but not fully exposed as user editing actions. The HTML view is covered by source/type/build checks, not observed browser acceptance. Existing tests use synthetic fixtures only. Close the remaining package-specific UI/test gaps before declaring this bounded WP-4.1 scope complete. WP-4.2 and WP-4.3 are separate work packages with their own implementation and verification states; this package record must not be used as a gate for them.
