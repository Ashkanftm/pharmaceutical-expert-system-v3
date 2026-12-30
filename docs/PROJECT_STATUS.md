# Project Status — Current Engineering Snapshot

**Snapshot:** 2026-12-30  
**Active work:** PR #4, branch `work/software-execution-first-redesign-20261230`  
**Purpose:** Current implementation facts only. The Main Execution Plan remains the sequencing authority; this page does not replace it.

## Product and architecture

- Catalog v1.0 remains the Professor requirements baseline.
- Main Execution Plan rev1.1 remains the adopted execution sequence.
- D02 rev15.13 and D04 rev15.13 remain the accepted technical direction.
- The owner-approved clinical scope expansion is active, but does not establish patient-data or clinical-output readiness.
- The runtime remains a single modular Python application with a React/TypeScript frontend.

## Implemented foundations

- Strict FastAPI request handling, correlation IDs, bounded request bodies and stable error mapping.
- Evidence, claim, assessment and scientific-record domain contracts.
- Evidence-linked assessment workflow; assessments are human-supplied, not autonomously inferred.
- Local source acquisition and parsing for text, HTML, DOCX and PDF.
- Versioned source registration, SQLite persistence, retrieval candidates and source provenance.
- PostgreSQL scientific-record adapter with live integration tests in CI.
- Initial Professor execution kernel: versioned capability definitions, immutable commands, explicit dispatch, operation/data-class checks and fail-closed gating.
- Executable structural scientific-record completeness review.
- Executable structural claim/evidence integrity review: missing/inactive evidence, conflict-link integrity and provenance-field completeness are reported without scoring scientific truth.
- Partial local-source candidate retrieval over registered current scientific sources, returning source/version/hash/parser/locator metadata.
- Deterministic bounded task DAG planning: 100-node maximum, 20-level depth maximum, cycle/unknown-dependency rejection and blocked-prerequisite propagation.
- Sequential dependency-aware DAG execution runner: executes ready handlers in topological order, blocks dependents after failure, and continues independent tasks. `executed` means the handler returned successfully; acceptance checks are not evaluated.
- API routes for capability discovery, planning, single-capability execution and task-plan execution. Both execution routes use the default-deny A-12 authorization port.

## Current limits

- No free-text autonomous Professor reasoning or intent routing.
- No durable task scheduler/queue, automatic task decomposition, input/output reference resolution, acceptance-check evaluation, scientific synthesis engine or validated pharmaceutical computation capability.
- Retrieval relevance is not evidence qualification.
- No authenticated identity/authorization service or protected capability authoring. A typed default-deny authorization port gates both Professor execution endpoints; legacy assessment/source-registry endpoints are not yet connected to it.
- No patient-data processing or clinical recommendation generation.
- No qualified-healthcare-professional review workflow.
- PostgreSQL adapter verification does not mean the main application runtime is PostgreSQL-backed.

## Current safety disposition

Synthetic data is mandatory for development, demonstrations, tests, benchmarks and non-production evaluation. Patient-specific data remains blocked. Patient/general-knowledge separation, technical authorization, privacy controls, durable audit, retention/deletion, recovery and qualified-professional review must be implemented and verified before enabling patient-specific clinical workflows.

## Verification

Full CI run `52735441201` passed on branch head `6b5c2bbec6fd6da16396c127bd2b887462710819`: Python 3.11, 3.12, 3.13 and 3.14.7 each passed 273 unittest cases and 273 pytest cases (216 subtests reported per pytest run), including six live PostgreSQL 17 adapter integration tests per Python job. Frontend Node 20.19.0, 22.12.0 and 24.21.0 jobs passed typecheck, tests and production build; dependency vulnerability audits passed. Quality checks run `52735441197` also passed on the same head. This verifies the implemented contracts and tested runtime behavior only; it does not establish scientific validity, clinical readiness, or WP acceptance.

## Next engineering work

1. Verify the new DAG execution runner and `/execute-plan` API across the full CI matrix, including live PostgreSQL integration.
2. Add typed request/context interpretation and automatic bounded task decomposition; preserve explicit user intent and constraints.
3. Resolve task input/output references and implement real acceptance-check evaluation before treating a task as accepted.
4. Connect source retrieval to evidence qualification, contradiction analysis and provenance-preserving synthesis.
5. Implement versioned pharmaceutical/scientific computation capabilities and measurable domain verification.
6. Implement authenticated identity, scoped authorization, patient-data isolation, audit/recovery and qualified-professional review as one gated clinical safety path.

Do not treat documentation status, capability declarations or test success as proof of scientific validity, clinical readiness, regulatory compliance or overall project completion.
