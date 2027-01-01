# A-01 — Request and Interaction Gateway

> **Supersession note (2026-12-21):** The 2026-12-21 owner decision controls scope where this v1.0 specification's synthetic-only or patient-data/recommendation exclusions conflict. Existing A-01 and runtime are not patient-ready. Reconcile schemas, authorization, privacy, professional review, and acceptance evidence before enabling clinical workflows; synthetic non-production tests remain mandatory.

Purpose and responsibility
Validate request schema, intent/deliverable, constraints and context; assign a durable request/correlation identifier; reject malformed requests before use-case invocation.

Scope and exclusions
Transport owns JSON/HTTP conversion; composition owns runtime setup. Never infer scientific validity or user authority. Local-only default.

Source and architecture
Catalog v1.0 at accepted traceability depth; D02 rev15.13; D04 A-01. Fixed architecture boundary: logical module in one modular app.

Interface and data
Input: versioned JSON request validated strictly; required intent, constraints, schema version; bounded body and list sizes. Output: typed application command and request ID, or stable validation error. RequestContext carries received time, locale, idempotency key and non-sensitive correlation metadata only. Unknown fields reject.

State and processing
Validate before side effects; preserve request meaning and user text; no silent normalization. Idempotency collisions return conflict. Request lifecycle is received→validated→dispatched or rejected; terminal statuses are not promoted to capability/acceptance.

Errors, failure and recovery
INVALID_JSON/INVALID_FIELD/UNSUPPORTED_VERSION→400; BODY_TOO_LARGE→413; unsupported media→415; idempotency conflict→409; dependency unavailable→503. Safe messages only; no payload echo or stack trace. Invalid requests create no domain state.

Security, integrity and observability
Loopback bind by default; do not treat loopback as identity. Enforce technical authorization through A-12 for protected actions. Logs include correlation ID, result code and duration; omit request body and secrets.

Performance, reliability and configuration
No numeric SLA in approved baselines. Bound request size, parsing and timeouts; validate configuration at startup and fail before listener startup.

Dependencies
A-02 response contract; A-04 planning port; A-08 domain types; A-12 technical authorization; A-17 verification. OpenAPI is the transport schema source.

Acceptance criteria
1. Valid versioned requests form the documented typed command. 2. Invalid/unknown/oversize requests return stable safe errors with no domain side effects. 3. Correlation ID survives application and response. 4. Loopback default and redacted logging are verified. 5. Patient-specific requests are accepted only when A-12 authorization and the required patient-data safeguards are active and verified; otherwise the gateway fails closed. No external legal, licensing, or governance adjudication is added.

Verification and evidence
Schema positive/negative tests; body limit; unknown field; idempotency; correlation propagation; listener binding; logs checked for payload/secret leakage. Evidence: exact source hash, environment, test IDs/results, synthetic fixture hashes, report.

Work package mapping
WP-A01 in Plan Phase 8: T01 request schema/validation, T02 correlation/idempotency/error mapping, T03 API integration and evidence. The current API now exposes Professor capability discovery and explicit capability execution. This is a bounded implementation increment; full natural-language intake, authenticated identity, protected actions and clinical workflows remain incomplete.

Status
PARTIALLY IMPLEMENTED — REQUEST GATEWAY AND PROFESSOR CAPABILITY ENDPOINTS ADDED; CLINICAL-SCOPE SAFEGUARDS AND FULL A-01 VERIFICATION PENDING

