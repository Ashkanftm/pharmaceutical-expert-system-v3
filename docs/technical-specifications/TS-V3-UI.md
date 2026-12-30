# TS-V3-UI â€” User Workbench, Interaction, Accessibility, and Export

**Version:** 1.1  
**Status:** PARTIALLY COMPLETE â€” bounded submit/render design specified; capability and schema alignment pending  
**Owner component:** A-02 User Workbench & Result Renderer  
**Plan mapping:** Phase 13; WP-A02 T01â€“T04; integration/qualification in Phase 17; verification by A-17.  
**Related specifications:** TS-V3-A-01, TS-V3-A-02, TS-V3-API, TS-V3-APPLICATION, TS-V3-COMPOSITION, TS-V3-DOMAIN, TS-V3-PERSISTENCE, TS-V3-EVIDENCE, TS-V3-A-11, TS-V3-A-12, TS-V3-A-14, TS-V3-A-15, TS-V3-A-17.

## 1. Purpose and scope

> **Supersession note (2026-12-21):** The owner decision authorizes expanded advisory CDSS scope. This v1.1 specification and current UI remain a synthetic demo, not a patient-data-ready clinical workbench. Reconcile UI data classification, professional-review states, and security contracts before implementing expanded workflows.

The UI presents a local educational/presentation workflow and renders typed application results. It preserves claim/evidence meaning, uncertainty, conflict, provenance, limitations, and maturity. It does not produce scientific conclusions itself, call persistence adapters directly, choose model/tool providers, grant permissions, or convert a delivered artifact into an accepted one. The UI is a client in the existing modular application; this specification adds no process or service boundary.

The existing demo uses synthetic data and makes no clinical recommendations or validation claims; it is not evidence of the expanded clinical scope. No UI fields/workflows implement owner-handled legal, licensing, authority, or governance decisions.

## 2. Interaction and navigation model

### 2.1 Screens and workflow

1. **Home/status:** show local service readiness, current capability availability/maturity, boundary statement, and a clear action to begin. A health response is not presented as evidence of scientific capability.
2. **Request entry:** collect task/question, intended educational output, relevant constraints/context, and optional evidence/source references. Show supported input types and synthetic-data boundary. Do not collect patient identifiers, credentials, licensing determinations, or approval claims.
3. **Review request:** present normalized fields and validation warnings; user may edit or cancel before submission. Do not silently rewrite scientific values.
4. **Processing:** show request ID, current lifecycle status, and safe progress updates only when supplied by API. A timeout does not mean the operation failed or succeeded.
5. **Result:** render result state, claim sections, evidence/source links, provenance, assumptions, uncertainty, conflicts, missing information, limitations, and maturity. Distinguish source fact/claim, evidence, inference, hypothesis, recommendation, and conclusion. Empty/partial evidence is explicit.
6. **Export:** allow an explicit export action from a renderable result. Show the selected format and included content before generation. After generation, show artifact identity/hash and separate generated/downloaded states.

Navigation uses semantic links/buttons. Browser back navigation must not resubmit a mutation; reloading a result uses its stable result ID and a read operation. A new request gets a new request ID unless the API idempotency contract confirms a retry of the same submission.

### 2.2 API request and response contract

The frontend calls only the versioned `/api/v1` contract defined by OpenAPI and TS-V3-API. It does not call application/domain/repository classes or select adapters. All calls use JSON, strict schemas, bounded payloads, and request/correlation IDs.

**Request submission:** `POST /api/v1/assessments` using the existing typed assessment request schema. Required fields and current size limits are taken from OpenAPI; UI validation mirrors server rules for usability, but the server remains authoritative. Include an idempotency key only where the API declares it supported. Never automatically replay a POST after uncertain timeout.

The bounded UI exposes only request submission and rendering of that response. It has no assessment lookup, export, cancellation, protected-operation, or orchestration control. Those controls remain absent until corresponding API and dependency contracts exist.

**Read result:** no assessment result-read route is in the bounded API contract. The current UI renders only the POST response held in tab memory. A future `GET /api/v1/assessments/{assessment_id}` may be added only by a separately specified API and application read port; until then, refresh/reload cannot recover the result and the UI must not imply it can.

**Errors:** API errors use the shared envelope with stable code, safe message, request ID, and retryability. The frontend preserves these fields in its request error. Legacy top-level message parsing is compatibility-only. Network and malformed server responses map to the local-service unavailable message. It never displays stack traces or echoes raw payloads.

### 2.3 Client session and state management

Keep draft request and active result state in memory for the browser tab. Persist no scientific payload, credentials, or patient data to local storage, session storage, analytics, or URL query parameters. A refresh may lose an unsubmitted draft; communicate this before leaving when feasible. A completed result can be reloaded by an opaque result ID only if the API supports lookup and technical access allows it. No client-side role or capability claim grants authorization.

Client states are `IDLE`, `EDITING`, `VALIDATING`, `SUBMITTING`, `SUCCEEDED`, `EMPTY`, and `FAILED`. `PARTIAL`, `PROCESSING`, and cancellation states are reserved for future routes whose typed response and application lifecycle support them. The current bounded POST is synchronous; a client timeout or abort means OUTCOME_UNKNOWN and the UI must not claim cancellation, failure, or success. There is no result-read route for automatic reconciliation.

### 2.4 Loading, success, empty, partial, and error behavior

- **Loading:** provide a visible progress indicator and an accessible status announcement; keep the request ID available for support/debugging.
- **Success:** show only when the response status is a completed status and required result fields validate.
- **Empty:** show â€œno result/evidence returnedâ€ distinctly from a successful evidence-backed result; provide a safe next action.
- **Partial:** reserved for a future response schema that enumerates completed and missing stages; the current POST response does not permit partial success.
- **Field validation error:** identify field and corrective action, focus the first invalid field after submit, preserve safe draft input in memory.
- **Request error:** display stable safe message, correlation ID, and retryability. Preserve draft state.
- **Stale/broken source reference:** show an integrity warning and do not silently remove or replace it.
- **Conflict:** present both/all conflicting items and their provenance; no automatic resolution.

### 2.5 Authentication, authorization, cancellation, and retries

The current V3 runtime has no authentication/authorization behavior. The UI must not imply that loopback is identity. Until A-12 is implemented, only currently allowed local non-protected operations are exposed; protected writes, execute, or protected-component changes are unavailable and fail closed at the service boundary. Do not add owner/governance approval controls as a UI workflow. If A-12 later provides an authenticated principal and authorization decision, the UI displays only safe allow/deny/step-required results; it does not decide permissions.

The current bounded UI has no result-read or cancellation route and performs no automatic retry. On POST timeout or disconnect, show OUTCOME_UNKNOWN, retain the request ID, explain that the server may have committed, and do not offer resubmit as a safe retry. A client abort stops waiting only and is never represented as server cancellation.

## 3. Validation and domain rendering

Validate required fields, types, enumerations, length/size limits, and cross-field constraints before submit; server validation is authoritative. Keep numeric values and units as supplied; do not perform silent conversion. Render `MissingValue` reasons distinctly (unknown, not measured, not applicable, censored, withheld, invalid). Preserve source namespace/external ID/version, digest, locator, and acquisition time where present. Keep measurement/observation, prediction/model output, calculation, and expert judgment labels distinct.

## 4. Accessibility requirements

- Complete all actions by keyboard; logical tab order follows screen order. No keyboard trap. Escape closes transient non-destructive dialogs; destructive/cancel actions require explicit labeled control.
- Use semantic landmarks (`header`, `nav`, `main`, `section`, `footer`) and hierarchical headings; one page-level H1. Use native form controls and buttons.
- Every control has a persistent accessible name; helper text and constraints are connected by `aria-describedby`. Required state and invalid state are programmatically conveyed.
- On route/screen changes, move focus to the new H1 or primary content region without unexpectedly resetting focus during progress updates. After submit validation failure, focus the error summary and provide links to invalid fields.
- Announce submission start, completion, partial result, and error through a polite status region; use assertive announcement only for blocking errors requiring immediate action. Do not repeatedly announce timer/progress noise.
- Error summary includes text, affected field, and correction; each field error is associated with the input. Screen-reader output includes result status, evidence source/title/version, uncertainty/conflict labels, limitations, and export state.
- Meet WCAG 2.2 AA contrast targets for text and controls (4.5:1 normal text; 3:1 large text and essential non-text UI). Status is never conveyed by color alone; use text/icon/shape plus color. Respect reduced-motion preference.
- Tables have captions and header associations. Evidence links have meaningful names including source/section, not â€œclick hereâ€. Modal dialogs have accessible names, contained focus while open, and restore focus on close.

**Accessibility acceptance:** keyboard-only traversal and operation; screen-reader review of form/error/result/export flows; automated accessibility scan with zero critical/serious violations; contrast measurement for each theme/state; zoom/reflow at 200%; reduced-motion check. Record tool/version, browser/OS/assistive technology, findings, and limitations.

## 5. Export and artifact delivery contract

### 5.1 Formats and scope

Initial export formats are **UTF-8 JSON** (machine-readable typed result and provenance manifest) and **PDF** (human-readable presentation, only if a deterministic approved renderer is available). If the PDF renderer is not supplied by an approved dependency/package, PDF remains unavailable; do not add a dependency silently. No export format executes embedded content. CSV is excluded until a tabular schema preserves units, missingness, provenance, and relationships without loss.

### 5.2 Request and response

UI sends an explicit export request through A-11â€™s application port (never directly to persistence): result/artifact ID, format, schema/template version, selected sections, source-reference inclusion flag, and request/correlation ID. A-11 verifies the result exists, caller is technically authorized where required, and requested fields are exportable.

Response states are `REJECTED`, `GENERATING`, `GENERATED`, `DELIVERY_PENDING`, `DELIVERED`, or `FAILED`; it carries artifact ID/version, media type, byte length, SHA-256, creation time, included source refs, limitations, and safe error. Generation, browser download, external transfer, registration, approval, and acceptance are distinct events. The app only supports local download; no external transfer workflow.

### 5.3 Content and integrity

JSON export preserves typed claim/evidence/assessment records, IDs and versions, status/maturity, uncertainty, conflicts, missingness, units, source identifiers/versions/locators/digests, method/configuration refs, limitations, and current synthetic-demo non-clinical/not-validated labels. PDF, if enabled, presents the same content and clearly identifies omitted detail; any omission is enumerated in an export manifest. Never omit a conflict or limitation silently.

Use a deterministic filename: `pharmaceutical-professor-{result-id}-{artifact-version}.{json|pdf}` with unsafe characters replaced by `-`. Browser download filename is a suggestion, not a trusted path. Verify SHA-256 and byte length before exposing download. Re-downloading the same immutable artifact returns the same bytes/hash; revised content creates a new artifact version.

### 5.4 Failure, interruption, security

Invalid format/section returns field error; absent result returns not-found; authorization deny returns unavailable/denied without disclosing protected resource details; storage/renderer failure returns `FAILED` and safe correlation ID. Interrupted generation leaves no `GENERATED` artifact unless a complete validated file and manifest were atomically persisted. Interrupted browser download may be retried from the immutable generated artifact. No export payload is logged. Temporary files use a controlled application temp area, restrictive platform permissions where available, and cleanup after success/failure; failure cleanup is reported. No encryption/backup/retention guarantee beyond existing platform behavior is claimed.

**Export acceptance:** format schema validates; JSON round-trip preserves every typed field; PDF (if enabled) is checked for semantic parity and accessibility; source refs and limitations are present; byte count/hash recompute; interrupted generation creates no falsely completed artifact; retry returns same artifact hash; authorization deny blocks protected export; secrets/payload are absent from logs; delivery state is not labeled approval/acceptance.

## 6. End-to-end acceptance scenarios

1. **Valid synthetic request:** enter supported request, review, submit once, receive request ID, render completed result with source/provenance/limitations, export JSON, recompute hash, and verify displayed artifact state.
2. **Client validation:** omit required field and provide invalid enum; error summary receives focus, field is announced, correction clears error, no POST occurs before valid input.
3. **Server validation:** submit malformed/unsupported request through API; stable safe code/correlation displayed, no stack trace/payload echo, draft preserved.
4. **Empty/partial result:** render no evidence and partial result distinctly; show missingness/limitations and do not style as completed evidence-backed result.
5. **Conflicting evidence:** display both sources, source versions, and disagreement; no automatic resolution.
6. **Timeout and retry:** GET read timeout allows bounded user-confirmed retry; uncertain POST timeout is not resent without supported idempotency; explain processing uncertainty.
7. **Cancellation:** when supported, send cancel request and wait for server status; if unsupported, stop waiting but state server processing may continue.
8. **Authorization denial:** protected operation is unavailable/denied, does not reveal sensitive details, and does not offer an owner-governance workflow. Loopback alone never indicates identity.
9. **Export failure/interruption:** simulate renderer/storage failure and interrupted file write; no complete artifact status appears; retry only from valid immutable artifact or regenerate under new attempt.
10. **Accessibility:** keyboard-only and assistive-tech flow through validation, result, conflict and export; verify focus, announcement, accessible names, contrast, non-color status, 200% zoom and reduced motion.
11. **Integrity regression:** change source or result version before export; stale reference is surfaced and export refuses/reports mismatch rather than silently substituting latest content.

For each scenario, evidence records spec version, exact UI/API/application build hashes, browser/OS, API fixture and hash, synthetic source/result IDs, test steps, expected/actual output, accessibility tool/AT versions, result, deviations, and limitations. Acceptance requires all mandatory scenarios pass with no unresolved critical/serious accessibility, integrity, privacy, or boundary defect. This is design acceptance criteria; no runtime tests were run here.

## 7. Dependencies, tasks, and status

**Dependencies:** TS-V3-API (OpenAPI/error schema); TS-V3-A-01 (request context); TS-V3-APPLICATION (use-case contract); TS-V3-DOMAIN (result semantics); TS-V3-COMPOSITION (local runtime); TS-V3-A-11 (artifact generation/version/export manifest); TS-V3-A-12 (technical authorization when implemented); TS-V3-PERSISTENCE (artifact storage where selected); TS-V3-EVIDENCE and A-15 (provenance/integrity); A-14 (evaluation); A-17 (verification).

**Ordered tasks:** WP-A02-T01 screen states, API mapping, memory-only session and validation; WP-A02-T02 keyboard/screen-reader/contrast behavior; WP-A02-T03 A-11 export contract and JSON implementation selection; WP-A02-T04 E2E, failure/recovery and accessibility evidence. Prerequisites: approved API/OpenAPI schemas and A-11 artifact port; A-12 is a hard dependency only for protected operations, which remain unavailable until it exists.

**Acceptance/evidence:** Section 6 scenarios and Section 4/5 criteria; A-17 test report plus manifest/hash and accessibility evidence in a future authorized work package.

**Status:** PARTIALLY COMPLETE. Submit/render interaction, boundary, accessibility, and future export acceptance criteria are specified. The broad workbench spec includes read/export flows that are not available in the bounded backend; those capabilities remain excluded, and the current UI implementation must be reconciled to this limited surface before Phase 3 acceptance. Runtime/accessibility verification remains pending.
