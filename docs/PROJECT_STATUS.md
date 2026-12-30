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
- Deterministic bounded task DAG planning: 100-node maximum, 20-level depth maximum, cycle/unknown-dependency rejection and blocked-prerequisite propagation. Planning does not execute or authorize tasks.
- API routes for capability discovery, task planning and explicit capability execution.

## Current limits

- No free-text autonomous Professor reasoning or intent routing.
- No task execution scheduler, scientific synthesis engine or validated pharmaceutical computation capability.
- Retrieval relevance is not evidence qualification.
- No authenticated identity/authorization service or protected capability authoring. A typed default-deny authorization port now gates the Professor execute endpoint, but legacy assessment/source-registry endpoints are not yet connected to it.
- No patient-data processing or clinical recommendation generation.
- No qualified-healthcare-professional review workflow.
- PostgreSQL adapter verification does not mean the main application runtime is PostgreSQL-backed.

## Current safety disposition

Synthetic data is mandatory for development, demonstrations, tests, benchmarks and non-production evaluation. Patient-specific data remains blocked. Patient/general-knowledge separation, technical authorization, privacy controls, durable audit, retention/deletion, recovery and qualified-professional review must be implemented and verified before enabling patient-specific clinical workflows.

## Verification

The earlier baseline commit `35cc1a532e420bfea30e1f0d28f69eb4d7b1d96c` passed Quality and CI, including Python 3.11–3.14.7, Node 20.19.0/22.12.0/24.21.0 and six PostgreSQL integration tests per Python job. Quality checks passed (run `52724748988`). Full CI passed on the implementation/status head (run `52724939489`): Python 3.11, 3.12, 3.13 and 3.14.7; Node 20.19.0, 22.12.0 and 24.21.0; PostgreSQL 17 adapter integration and dependency audits. The subsequent commit only updates this status snapshot; no runtime code or workflow changes followed the passing run.

## Next engineering work

1. Complete and verify the Professor capability kernel and its HTTP contract.
2. Add a typed request/context model and bounded task planner.
3. Connect source retrieval to evidence qualification, contradiction handling and provenance-preserving synthesis.
4. Implement versioned scientific computation capabilities.
5. Develop workbench output and artifact delivery around typed Professor results.
6. Implement clinical identity, authorization, data isolation and professional-review workflow as one gated safety path.

Do not treat documentation status, capability declarations or test success as proof of scientific validity, clinical readiness, regulatory compliance or overall project completion.
