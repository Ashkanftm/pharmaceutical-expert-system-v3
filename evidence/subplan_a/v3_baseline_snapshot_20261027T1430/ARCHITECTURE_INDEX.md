# Architecture index

- `backend/src/pharma_expert/domain/`: immutable validated records for provenance, evidence, claims, conflicts, assessments, and task state.
- `backend/src/pharma_expert/application/`: use cases and repository port for the assessment workflow; includes an in-memory adapter for local execution and tests.
- `backend/src/pharma_expert/api/`: transport-neutral conversion between JSON-compatible payloads and application use cases.
- `frontend/src/`: React status shell; it is not connected to a backend transport.

Dependencies point inward: API code calls application use cases, application code uses domain records and a repository protocol, and domain code has no project-layer dependencies.
