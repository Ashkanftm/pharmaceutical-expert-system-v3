# Architecture Index

The product architecture and current implementation are described in [Professor Architecture](PROFESSOR_ARCHITECTURE.md). This index is intentionally short; it does not duplicate component specifications or execution evidence.

## Controlling sources

- **Requirements and Professor identity:** owner-approved Project Catalog v1.0 content reissue.
- **Architecture and technical direction:** owner-approved D02 rev15.13 and D04 rev15.13.
- **Execution order:** owner-adopted V3 Main Execution Plan rev1.1.
- **Scope expansion:** `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` (advisory clinical decision support and real patient records are approved future scope, not current technical readiness).
- **Engineering method:** [Software Execution First](../PROJECT_ENGINEERING_POLICY.md).

## Runtime shape

One modular Python application under `backend/src/pharma_expert/`, with a React/TypeScript frontend under `frontend/`. Packages are logical boundaries, not deployed services.

| Boundary | Runtime location | Current state |
|---|---|---|
| Request and transport | `api/` | Implemented; strict FastAPI request validation and local compatibility server |
| Capability definitions | `domain/capabilities.py` | Implemented; immutable versioned definitions |
| Professor execution kernel | `application/professor.py` | Explicit capability/operation dispatch, fail-closed gates, bounded DAG planning and sequential dependency-aware execution |
| Capability handlers | `application/professor_capabilities.py`, composition-bound retrieval handler | Scientific-record structural review, claim/evidence integrity review and registered local-source candidate retrieval |
| Evidence and assessment | `domain/models.py`, `application/assessment_workflow.py` | Typed records and user-supplied evidence-linked assessments; not autonomous reasoning |
| Scientific records | `domain/scientific_records.py` | Typed values, missingness, units, provenance and reconstruction contracts |
| Source ingestion and retrieval | `integrations/` | Local text/HTML/DOCX/PDF ingestion and lexical candidate retrieval |
| Persistence | `infrastructure/` | SQLite local adapter; PostgreSQL scientific-record adapter tested separately; not composed as the application-wide runtime |
| Composition | `composition/` | Runtime and Professor construction |
| Identity and authorization | `application/authorization.py`, `identity/` | Typed A-12 request/decision port and default-deny execution gate exist; authenticated principal, policy store and scoped grants are not implemented |
| Planning, synthesis, computation and reporting | `application/`, `scientific/`, `reporting/` | Partial or not implemented; see Professor Architecture |

## Current capability truth

The runtime exposes capability discovery, `POST /api/v1/professor/plan`, `POST /api/v1/professor/execute` and `POST /api/v1/professor/execute-plan`.

- Executable: scientific-record structural completeness review and structural claim/evidence integrity review.
- Partial: lexical retrieval from registered current local scientific-source versions; retrieval is not evidence qualification.
- Gated: patient-record processing and clinical recommendation generation.
- Not implemented: free-text autonomous reasoning, automatic task decomposition, LLM/provider orchestration, durable task scheduling/queueing, reference resolution, acceptance-check evaluation, clinical validation and qualified-professional review workflow. The bounded DAG runner executes registered ready handlers in topological order; handler execution is not task acceptance.

No source document, specification, registry entry or successful test should be interpreted as proof of an unimplemented capability. Default API execution is denied until a real authorization port is injected. The API data_class is caller-declared, not a PHI classifier; clinical scope approval is not patient-data readiness.

## Source of implementation truth

Prefer current code, executable tests and CI results for implementation status. Use the owner-adopted Main Plan for sequence and the existing WP/technical specification for intended work. Historical readiness snapshots and prior implementation packages are not current runtime status. Do not duplicate them into new registers.