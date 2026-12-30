# TS-V3-CROSS-CUTTING-FOUNDATION

> **Supersession note (2026-12-21):** This v1.0 contract's blanket patient-data/clinical-use exclusions are superseded in product scope by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; the required technical safeguards remain relevant. This design has not been reconciled for expanded use. Follow the impact register and do not treat its blanket rejection text as current scope.

**Version:** 1.0  
**Status:** SPECIFICATION BASELINE RECORDED â€” PHASE 2 EXIT NOT ACCEPTED; RUNTIME VERIFICATION AND ACCEPTANCE PENDING  
**Authority:** Catalog v1.0; D02 rev15.13 is owner-accepted; D04 rev15.13 is owner-approved by the explicit 2026-11-07 decision in `docs/DECISIONS.md`; its immutable source carrier and verification JSON retain historical pending-approval wording, which must remain visible; V3 plan rev1.1. This v1.0 contract has not been reconciled for the expanded scope in `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`.

The approved product-scope reference on this line is superseded in part by owner decision `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` (2026-12-21). This v1.0 contract has not yet been reconciled for expanded patient-data/CDSS requirements.

## Scope

This contract is the canonical Phase 2 cross-cutting design for data, state, security, audit, provenance, observability, interface behavior, and recovery. It does not assert that future Professor capabilities are implemented, authorize clinical use, or add owner-handled governance workflows. Row-level realization and verification links are in `evidence/p2_01/P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv` and `P2-34_DESIGN_VERIFICATION_CASES.csv`.

## Identity and correlation

Domain identifiers are opaque namespaced strings. Record version and schema version are separate. Every command and event carries command, correlation, and causation identifiers. Identifiers are immutable and never reused after deletion or failed creation.

## Scientific data and provenance

Evidence, Claim, Assessment, EvidenceConflict, ScientificRecord, SourceMetadata, ProvenanceLink, Quantity, MissingValue, and QualityFlag remain distinct typed records. A claim does not become evidence; an assessment outcome does not replace uncertainty or provenance. Derived records bind method and version, canonical parameters, assumptions, input record IDs and versions, input hashes, and output hash. Supersession creates a successor and preserves the predecessor. Contradictions remain explicit relationships.

The canonical serialization and compatibility rules are in TS-V3-PERSISTENCE. Source acquisition records source namespace, external ID, source version, locator, acquisition timestamp, and content hash when bytes are available. Absence of source bytes is explicit and cannot be represented as a verified hash.

## State model

Commands move through RECEIVED, VALIDATED, RUNNING, and one terminal state: SUCCEEDED, PARTIAL, REJECTED, FAILED, or CANCELLED. PARTIAL is allowed only when the command schema identifies completed and missing stages. A durable mutation commits once at SUCCEEDED or an explicitly permitted PARTIAL result. Validation failure creates no domain mutation. Cancellation before commit creates no record; after commit it returns the committed result.

Persisted scientific records are CURRENT or SUPERSEDED. Correction creates a new version. No state transition changes scientific validity, approval, or legal status.

## Technical authorization and boundaries

The former blanket patient-data/clinical-recommendation rejection rule is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; no intake security redesign is thereby established. Retain technical authorization and untrusted-content safeguards, and reconcile typed intake policy before enabling clinical workflows.

Trust boundaries are browser to loopback API, API to application, application to adapters, adapters to local files or PostgreSQL, and approved integration adapters to external systems. Loopback never establishes identity. Until A-12 is implemented, only current non-protected local assessment and review operations are exposed. Protected execution, external transfer, permission changes, source registration, and destructive retention operations are unavailable and fail closed.

Future authorization decisions accept an authenticated principal, operation, resource, purpose, and context and return ALLOW or DENY with policy version and reason code. Application entry points enforce the decision; the UI cannot grant permission. Owner-handled legal, licensing, regulatory, organizational, and governance decisions remain outside runtime authorization.

The historical blanket rejection of identifiable patient data or clinical recommendations is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. Until the required safeguards and readiness evidence are implemented and verified, patient-data and clinical-recommendation requests must fail closed before persistence. Demonstration and test fixtures remain synthetic and labeled; typed intake security controls require versioned reconciliation before clinical processing is enabled.

Read, write, and execute permissions are evaluated independently for the exact resource and operation. A protected configuration, policy, model/tool allowlist, schema, migration, export target, or security setting requires explicit protected-change authorization. Human decision authority remains with the identified human; a model, imported document, UI state, or successful prior operation cannot grant or inherit it.

Browser input, source documents, retrieved text, metadata, generated text, provider responses, filenames, archives, and serialized records are untrusted content. They remain inert data and cannot redefine system instructions, choose tools, expand resource scope, grant authorization, reveal secrets, or execute code. Orchestration and adapters accept only allowlisted typed operations, validate structured output, bound content and execution resources, and keep provider/tool execution disabled when those controls are unavailable.

Secrets are referenced through validated configuration and secret-capable deployment mechanisms. They never appear in request/response schemas, status, configuration digests, logs, audit payloads, exported artifacts, fixtures, or error details.

## Audit and observability

Operational logs and durable audit events are separate. Logs contain timestamp, severity, event name, runtime ID, correlation ID, component, duration, and safe error category; they exclude payloads, secrets, DSNs, raw source text, and patient identifiers.

Consequential durable events contain event ID, schema version, timestamp, actor or system principal, operation, resource ID and version, command, correlation and causation IDs, policy decision reference, before and after versions, outcome, and event hash. Events are append-only; correction appends a compensating event. A-15 durable storage is not implemented, so current JSON logs are not acceptance evidence.

## Retention and recovery

The initial local runtime has no automated retention or deletion. Operators manage SQLite files outside the running process. PostgreSQL backup, restore, encryption, and retention remain deployment responsibilities until specified. Application code never silently deletes or expires scientific records.

Recovery verifies configured schema, canonical payload hashes, version links, and required provenance before readiness. Failure leaves readiness false and does not fall back. Restore testing demonstrates counts, hashes, supersession links, and provenance equivalence using synthetic fixtures.

## Foundation verification cases

| ID | Expected behavior |
|---|---|
| P2-FND-001 | Invalid request returns the safe error envelope with matching correlation and no mutation. |
| P2-FND-002 | Same idempotency key and digest returns the original result; a changed digest conflicts. |
| P2-FND-003 | SQLite and PostgreSQL fixtures round-trip identical typed values and payload hashes. |
| P2-FND-004 | Unknown schema version fails without migration or mutation. |
| P2-FND-005 | Probe failure keeps readiness false and never selects fallback storage. |
| P2-FND-006 | Cancellation before commit creates no record; after commit returns the committed result. |
| P2-FND-007 | Until patient-data and clinical-workflow readiness gates pass, patient-data or clinical-recommendation requests fail closed before persistence. |
| P2-FND-008 | Logs carry correlation and safe category without payload, secret, DSN, or source text. |
| P2-FND-009 | Supersession preserves predecessor bytes and links the successor. |
| P2-FND-010 | Changed input hash causes reconstruction failure. |

These cases pass only when executed against identified builds and fixtures with expected and actual results recorded.

The current machine-readable package contains 727 applicable atomic realization contracts and 727 linked design verification cases; 138 source units are non-atomic or out of scope. The earlier 736/736 narrative count is superseded as a current file-population statement; see the Phase 2 exit matrix for the unresolved lineage discrepancy. The ten interface-control cases are `P2-IF-01` through `P2-IF-10`. All cases remain `NOT_RUN` and `NOT_ACCEPTED`; design completeness does not promote their execution state.

## Canonical data ownership and parity

Application use cases own command lifecycle; domain types own scientific invariants; persistence owns transaction, integrity, migration, and recovery behavior; A-15 owns durable technical events; A-14 owns operational/evaluation measures; A-12 owns technical authorization decisions. PostgreSQL is the canonical relational store and SQLite is the local/test adapter. Both must consume the same canonical payload bytes and pass the same conformance fixtures. This is a parity contract, not evidence that PostgreSQL parity has been executed.

`null` is accepted only where a schema explicitly permits absence. Scientific unknown, not-measured, below-limit, not-applicable, and unavailable states use typed missingness and never collapse to `null`, zero, empty string, or omission. Units use declared dimensions and UCUM-compatible symbols. Duplicate identity/version is a conflict; scientifically similar records are never silently merged.

Backup and restore are deployment operations over canonical persisted records and A-15 events. A valid restore proves schema recognition, counts, payload hashes, version/supersession links, provenance links, event-chain integrity, and application readability using synthetic fixtures. Until that case passes, no backup or disaster-recovery claim is permitted.

## Phase 3 entry sequence

1. Add shared command, result, error, and runtime-descriptor schemas.
2. Normalize API error translation, request limits, correlation, and status.
3. Add canonical persistence envelopes, version checks, and adapter conformance fixtures.
4. Integrate PostgreSQL scientific-record persistence through an application port and readiness probe.
5. Implement prohibited patient-data and clinical-use rejection.
6. Execute P2-FND-001 through P2-FND-010 before dependent features.

Planner, scheduler, reasoning provider, export, A-12 authorization, A-15 audit, retrieval, and lifecycle packs remain dependency-gated. Their absence blocks dependent features but does not block this foundation sequence.


Count reconciliation: the remaining 129 of 865 source units do not produce independent atomic realization rows under their recorded disposition (headings, context, overlap, restrictions handled at parent level, or exclusions).
