# TS-V3-API — REST and Local Process Entry Points

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-3.2; Plan Phase 8

## Contract

FastAPI exposes versioned `/api/v1` REST/JSON validated with Pydantic; OpenAPI is generated from route schemas. Existing local server entrypoint remains responsible for CLI/process/server lifecycle and binds loopback. Transport converts typed errors and does not select adapters.

## Request/response and failures

Strict schema rejects unknown fields. The bounded slice supports assessment submission, scientific-record review, status, liveness, readiness, and generated OpenAPI. It has no assessment read, cancellation, export, protected-operation, or orchestration endpoint.

All transport errors contain code, safe message, request ID, and retryability under one error object. The response request-ID header equals the envelope request ID. Invalid caller IDs are replaced. Validation is 422; workflow rejection is 400; absent routes are 404; unsupported methods are 405; declared bodies over 1 MiB are 413; unavailable readiness/dependency is retryable 503; uncaught failures are safe 500. No exception internals or payloads are returned or logged.

The synchronous bounded workflow has no application execution timeout. Client timeout or disconnect does not cancel server work and must not cause automatic POST retry. Retrying can conflict on stable IDs. Health/readiness describes runtime only. Loopback does not imply identity or authorization.

### Shared transport envelope

Every success response uses the route's declared Pydantic result schema. Every failure uses an error object containing code, message, request_id, and optional details. Details may contain field locations or retry metadata, but never payload values, credentials, stack traces, SQL, or provider text. X-Request-ID and error.request_id are identical.

The stable mapping is: schema input failure 422 invalid_request; domain precondition rejection 400 domain_rejected; missing resource 404 not_found; duplicate ID or version conflict 409 conflict; prohibited operation 403 operation_not_permitted; unavailable dependency 503 dependency_unavailable; deadline with confirmed non-commit 504 deadline_exceeded; uncertain commit 503 outcome_unknown with retryable=false; and unexpected failure 500 internal_error. Raw application exception text is never returned.

POST creation commands require a stable record ID or Idempotency-Key. Repeating a key with the same canonical request digest returns the original result; reuse with a different digest returns 409 idempotency_conflict. The current runtime implements synchronous POST assessment and scientific-record review only. Result-read, cancellation, and export remain unavailable until their application contracts exist.

The default request deadline is 30 seconds and maximum JSON body is 1 MiB. Entry adapters enforce both before domain mutation. Mutating requests receive no automatic transport retry.

### Canonical transport contract

Every /api/v1 request accepts or generates an opaque request_id of at most 128 safe characters and returns it as X-Request-ID. Mutation requests also carry an opaque client idempotency_key only on routes that explicitly declare support. The server validates the complete request before side effects. Unknown fields, malformed identifiers, invalid enum values, excessive collections, and payloads over the configured limit return 422 invalid_request.

Successful synchronous assessment creation returns 200 with request_id, assessment_id, status, and the typed result. A future asynchronous route must use 202 and a stable status resource; it must not reuse the synchronous response shape. Read routes are idempotent. Cancellation is unsupported until a route and application cancellation port exist; clients may stop waiting but must not report server cancellation.

All errors contain error.code, safe message, request_id, retryable, next_action, and field_errors. Required mappings are: schema input failure to 422 invalid_request; domain precondition rejection to 400 domain_rejected; absent resource to 404 not_found; duplicate or conflicting mutation to 409 conflict; denied protected operation to 403 operation_denied without resource disclosure; configured dependency outage to 503 dependency_unavailable; deadline expiry with confirmed non-commit to 504 deadline_exceeded; uncertain commit to non-retryable 503 outcome_unknown; unexpected failure to 500 internal_error. A response must never expose exception text, stack traces, credentials, or complete scientific payloads.

The transport deadline is configuration owned and cancellation propagates only where the application port declares cancellation safe. The API never retries a mutation. It retries no operation internally unless the called port is explicitly idempotent and the retry is bounded. If commit outcome is uncertain, return a non-retryable safe error and preserve correlation evidence for operator review.

## Security and verification

No auth behavior is present unless A-12 is separately implemented. CORS remains local-development-only. Verify schema, OpenAPI, error mapping, correlation, readiness, invalid startup config, and real request through default composition. Existing WP-3.2 evidence only; no new run claimed.

## Phase 3 executable contract

The Phase 3 starting surface is limited to GET /health/live, GET /health/ready, GET /api/v1/status, POST /api/v1/assessments, and POST /api/v1/scientific-records/review. Read, cancellation, export, protected actions, and external-provider routes are absent and return 404.

Every request receives an X-Request-ID. JSON validation failure is 422 invalid_request; domain or workflow rejection is 400 domain_rejected; duplicate identifier is 409 conflict; missing record is 404 not_found; unavailable dependency or incomplete startup is 503 dependency_unavailable; a commit with unknown outcome is non-retryable 503 outcome_unknown; unexpected failure is 500 internal_error. Error bodies contain code, safe message, request_id, retryable, and next_action without payload or exception text.

POST operations are not automatically retried. Stable domain identifiers make replay return conflict without a second record. Current synchronous operations have no cancellation or partial-success response. Validation completes before mutation; repository failure leaves no partial record. The 1 MiB body limit and configurable 30-second default deadline below control this bounded contract; these are resource bounds, not service-level guarantees.

### Canonical bounded-runtime limits and outcome rules

This section controls over earlier draft wording in this file and related specifications where they conflict. The bounded local runtime rejects JSON request bodies larger than 1 MiB before parsing or mutation. A synchronous request deadline is 30 seconds by default and is configurable at composition; it is a resource bound, not a user-facing service-level guarantee. The server does not infer that work stopped when a client deadline expires.

The currently implemented synchronous POST routes are not idempotency-key routes. They require stable domain identifiers; a replay that encounters an existing identifier returns 409 conflict and does not create a second record. Clients never automatically retry a POST after timeout or connection loss. A future mutation may support idempotency only when its route schema, application command, and repository deduplication contract all declare the same key and canonical request digest behavior.

Validation is 422 `invalid_request`; a well-formed command rejected by a domain precondition is 400 `domain_rejected`; duplicate identifiers are 409 `conflict`; absent resources are 404 `not_found`; configured dependency failure is 503 `dependency_unavailable`; unexpected failure is 500 `internal_error`. A 504 `deadline_exceeded` is returned only when the application can establish that no commit occurred. If commit outcome is uncertain, return 503 `outcome_unknown`, set `retryable` false, include the request ID and safe next action, and do not suggest resubmission. The current runtime has no result lookup route, so the response must explicitly state that automated reconciliation is unavailable.

The bounded routes are synchronous and return either a complete typed result or an error; they do not return partial success. Client disconnect/abort stops waiting only. Server cancellation exists only for a future route with a declared cancellation port and observable terminal state. Automatic retries are disabled for the current runtime, including reads; a later read retry policy must be explicitly declared by the route and remain bounded.
