# Impact Register — OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001

**Status:** Initial controlled impact analysis; reconciliation and implementation evidence pending.  
**Decision:** [`ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md`](OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md)  
**Sequence authority:** V3 Authoritative Main Execution Plan rev1.1 Comprehensive; 22-phase structure is unchanged.

## Disposition

The new owner decision supersedes the previous blanket non-clinical/synthetic-only/no-patient-data/no-recommendation boundary. It does not itself reconcile downstream architecture and technical contracts or establish implementation, verification, scientific validation, regulatory compliance, or acceptance. Until downstream contracts are reconciled, no real patient payloads or clinical recommendation behavior are enabled. Development, demonstration, benchmark, and automated-test fixtures remain synthetic. This requirement applies to non-production evaluation datasets; it does not restrict permitted real scientific/pharmaceutical source material to synthetic content. Real scientific sources and real patient records are distinct classes, and patient records remain gated separately.

## Affected active sources and existing identities

| Existing source / identity | Conflict or impact | Required disposition |
|---|---|---|
| Root `AGENTS.md` V3 boundary | Blanket non-clinical, synthetic-only, and patient/recommendation prohibitions conflicted with the new decision. | Updated to reflect expanded intended scope and the current technical-reconciliation gate; external legal/governance exclusion retained. |
| `docs/DECISIONS.md` active boundary and current-direction summary | Recorded non-clinical scope as active. | New decision added as current and the 2026-11-01 boundary marked superseded in part; historical decision text preserved. |
| `docs/V3_WORKING_BASELINE.md`, `docs/PROJECT_MEMORY.md`, `README.md`, `docs/ARCHITECTURE_INDEX.md` | Repeated stale boundary or presented synthetic-only use as product-wide. | Current statements updated; synthetic-only demos/tests retained and current runtime limitations stated. |
| `TS-V3-CROSS-CUTTING-FOUNDATION.md`, `TS-V3-COMPONENTS-A03-A17.md` (including A-06/A-09/A-12/A-14/A-15/A-17), `TS-V3-A-01.md`, `TS-V3-UI.md`, `TS-V3-DOMAIN.md`, `TS-V3-PERSISTENCE.md`, `TS-V3-SPECIFICATION-STANDARD.md`, and related interface/register records | Some contracts prohibit patient input/recommendations or assume synthetic-only assessment/evaluation. They also define safeguards and dependencies that are not implemented. | Reconciliation notices/updates mark stale blanket exclusions superseded where addressed; full versioned reconciliation against this decision and Catalog/D02, plus mapping to existing identities/evidence, remains. Do not infer architecture approval from this impact record. |
| Phase 5, WP-A06 / TS-V3-A-06; related A-11, A-14, A-15, A-17; WP-4.2 | Source ingestion, knowledge separation, privacy/security, provenance, recovery and verification now include expanded future requirements. Existing implementation coverage is partial and must be verified per capability. | Continue real scientific/pharmaceutical source ingestion independently of patient-data readiness, using explicitly supplied inputs and supported technical adapters. Synthetic data remains mandatory for non-production fixtures/evaluation, but is not a restriction on real scientific sources. Keep patient records separately gated until all applicable controls pass. WP-4.2 remains the persistence architecture identity. |
| Later plan work packages: A-01/A-02, A-03–A-05, A-07–A-16, and integration/evaluation/release work | Patient-specific intake, review workflow, reasoning, authorization, audit, evidence and evaluation contracts may be affected. | Map detailed clauses and dependencies without changing any WP, Subplan, phase or step identity. |

## Required technical reconciliation gates

1. **Security and identity:** authenticated principals, resource-scoped authorization, fail-closed behavior, protected operations, and safe handling at every API/UI/adapter boundary. Existing A-12 contract is not implemented; loopback is not identity.
2. **Patient-data protection:** data classification and separation, secure storage/transmission, logging/redaction, controlled access, retention/deletion semantics, and recovery. Current SQLite/local runtime has no encryption, authentication, durable audit, or managed retention guarantee.
3. **Patient/general knowledge separation:** patient-specific information must not be promoted automatically into general scientific memory; define permitted references, derived artifacts, isolation and export semantics.
4. **Clinical workflow semantics:** preserve system-generated output, professional review/assessment, final professional decision and subsequent action independently. Do not imply recommendations are authorized decisions.
5. **Evidence and uncertainty:** exact source/version/chunk provenance; stale, contradictory, missing and insufficient data; uncertainty and limitations; qualification/review transitions without implicit promotion.
6. **Reliability and reproducibility:** atomic persistence, audit events, restart/reconstruction, failure recovery, concurrency, idempotency, and reproducible evaluation on synthetic fixtures.
7. **Test/evaluation boundary:** all test and benchmark datasets remain synthetic; no patient data in repository fixtures, logs, reports, or build artifacts. Define evidence criteria for the expanded capability without claiming scientific or clinical validation prematurely.

## Plan and status

The owner explicitly preserves the adopted plan's 22 phases and all existing identities. This record does not rewrite the DOCX plan or assign new work packages. Phase 5 remains OPEN at Step 63 under WP-A06 / TS-V3-A-06, integrated with WP-4.2. Phase 5 completion remains subject to its original exit gate. PostgreSQL remains NOT VERIFIED absent successful real integration tests.

## Next controlled work

Reconcile the cross-cutting security/data contracts and A-06/A-12/A-15 boundaries into versioned technical specifications and explicit existing WP tasks, then implement only tasks whose prerequisites are satisfied. Continue real scientific-source ingestion and retrieval hardening independently of patient-record processing; keep non-production fixtures synthetic. The patient-data readiness gate does not limit Phase 5 scientific/pharmaceutical source classes to synthetic material.
