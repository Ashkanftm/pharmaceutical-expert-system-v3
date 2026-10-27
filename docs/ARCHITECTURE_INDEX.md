# Architecture index

- `backend/src/pharma_expert/domain/`: immutable validated records for provenance, evidence, claims, conflicts, assessments, and task state.
- `backend/src/pharma_expert/application/`: use cases and repository port for the assessment workflow; includes an in-memory adapter for temporary operation.
- `backend/src/pharma_expert/infrastructure/`: optional SQLite repository adapter that preserves evidence, claim, assessment, provenance, uncertainty and conflicts across service restarts when explicitly configured.
- `backend/src/pharma_expert/api/`: JSON-compatible conversion plus a bounded loopback HTTP assessment endpoint. Temporary per-request memory remains the default; SQLite persistence is opt-in with the database option.
- `frontend/src/`: React assessment form and result view, connected through the local Vite /api proxy.

Dependencies point inward: API code calls application use cases, application code uses domain records and a repository protocol, and domain code has no project-layer dependencies.

V.3 working design and scope: `docs/V3_WORKING_BASELINE.md`. First package criteria: `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md`. Optional persistence engineering interpretation: `docs/WP_V3_02_LOCAL_PERSISTENCE.md`. Requirement-to-component and selected invariant links: `evidence/subplan_a/v3_working_baseline/`. The 17-component D04 architecture is a historical design input, not a claim that all components are implemented.
