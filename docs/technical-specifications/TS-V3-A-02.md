# A-02 — User Workbench and Result Renderer

Purpose and responsibility
Present plans, evidence-backed answers, citations, uncertainty, conflicts, assumptions, artifacts and execution history without changing scientific meaning.

Scope and exclusions
Local UI and artifact rendering only. The renderer does not perform scientific inference or generate clinical recommendations; it may render a typed upstream recommendation only after the clinical-scope contracts and safeguards are implemented and verified. This v1.0 contract does not yet define the patient-specific recommendation payload or qualified-professional review state. No approval inference, external action, or hidden status promotion is permitted.

Source and architecture
Catalog v1.0 at accepted depth; D02 rev15.13; D04 A-02. UI is a client boundary in the modular application.

Interface and data
Consumes versioned typed result: request/result IDs, status, ordered sections, claims, evidence links, uncertainty, conflicts, assumptions, provenance, limitations, maturity and export version. Emits accessible UI interactions and versioned export preserving identifiers. Unknown values display explicitly.

State and processing
UI states: loading, ready, empty, blocked, error, partial. Claim/evidence/inference categories remain distinct. Export success does not mean delivered, registered, approved or accepted.

Errors, failure and recovery
Unavailable field shows unknown; stale/broken reference shows warning; network timeout allows bounded retry only for idempotent reads; export failure is reported and does not lose current view.

Security, integrity and observability
Escape source text; prevent script injection; no secrets or sensitive payloads in local storage/telemetry. Preserve artifact hash and source IDs in exports.

Performance, reliability, configuration
No SLA baseline. Keep rendering bounded for large results; gracefully paginate or summarize while retaining full downloadable artifact. Configured API base must remain local by default.

Dependencies
A-01 API/OpenAPI; A-08 result schema; A-09 synthesis; A-11 artifact exports; A-14 status metrics; A-17 verification.

Acceptance criteria
1. Citation and source identifiers survive rendering/export. 2. Uncertainty, conflicts, missingness and limitations remain visible. 3. Untrusted content is escaped. 4. Error and partial states are distinguishable. 5. Keyboard/accessibility and synthetic end-to-end checks pass.

Verification and evidence
Component/type tests, accessibility checks, XSS fixtures, export round-trip, API contract integration, error/empty/blocked rendering. Evidence includes build/environment, fixture hashes, tests/results, limitations.

Work package mapping
WP-A02 Phase 13: T01 typed result view, T02 error/accessibility/security states, T03 export and backend integration. No implementation performed.

Status
BASELINE SPECIFICATION RECORDED — CLINICAL-SCOPE RECONCILIATION AND VERIFICATION PENDING
