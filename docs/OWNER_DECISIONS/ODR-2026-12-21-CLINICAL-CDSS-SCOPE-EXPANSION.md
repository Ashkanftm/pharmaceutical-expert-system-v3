# Owner Decision: V3 Clinical Decision Support Scope Expansion

**Decision ID:** `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`  
**Authority:** Project Owner  
**Status:** OWNER-APPROVED — pending controlled document integration  
**Effective scope:** Pharmaceutical Professor System V3  
**Decision date:** 2026-12-21 (conversation record)

## Decision

V3 is authorized to support real pharmaceutical and clinical decision-support workflows, including actual patient records and identifiable information, patient-specific analysis and recommendations to qualified healthcare professionals. Outputs are advisory and must preserve professional review, assessment, final decision, and subsequent action as distinct states. This authorization does not assert clinical validation, regulatory compliance, implementation readiness, or acceptance.

Synthetic data remains mandatory for demonstrations, development fixtures, automated tests, benchmarks, and other non-production evaluation datasets. Patient-specific information must remain distinct from synthetic data and general scientific knowledge and must not automatically enter general scientific memory. Extensible source acquisition/ingestion routes and technically supported document, image, text, API, and database formats are intended scope.

Technical safeguards remain required: authentication and authorization, patient-data protection, secure storage and transmission, operation audit, isolation and controlled retention, source/evidence provenance, uncertainty and missing/contradictory/stale/insufficient-data handling, untrusted-content protection, recovery, and reproducibility. Legal, regulatory, licensing, ethical, and professional-governance determinations remain external; the product must not implement legal-permission adjudication or automated ethical/legal authorization decisions.

## Supersession and unchanged authority

This decision supersedes the previous V3 restrictions that made the product exclusively non-clinical, synthetic-data-only for all use, prohibited identifiable patient data, or prohibited clinical recommendations. Synthetic-only requirements continue for non-production datasets as stated above.

The adopted V3 Main Execution Plan rev1.1 retains its original 22 phases, identities, work-package hierarchy, Subplans, and traceability structure. Catalog v1.0 / D03 remains the controlling requirements baseline; D02 rev15.13 remains architecture and technical direction; the adopted plan controls sequencing. No existing implementation, verification, validation, or acceptance status is promoted by this decision.

## Implementation disposition

The decision authorizes the scope change. Controlled architecture, technical specifications, work-package acceptance criteria, and tests remain to be reconciled. Patient-data ingestion/storage and clinical recommendation execution remain gated until the relevant technical contracts and required evidence have been reconciled and implemented. Existing synthetic Phase 5 work may proceed only within its current approved local-source scope and must not imply clinical readiness.

## Traceability

The focused impact register is [`OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md`](../OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md). It identifies active conflicting requirements and the existing V3 component/WP identities without changing plan structure.
