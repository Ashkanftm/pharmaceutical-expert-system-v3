# TS-V3-COMPOSITION — Runtime Composition and Configuration

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-3.1/3.2; Plan Phase 3

## Contract

Composition alone constructs runtime, validates settings, configures operational logging and selects concrete repository adapters. API entrypoints request runtime from composition. Domain/application cannot read environment or instantiate infrastructure. Configuration parses once at startup; contradictory/missing required settings fail before serving. Local server binds loopback by default.

The runtime descriptor exposes runtime_id, configuration_digest, assessment_store_kind, scientific_record_store_kind, schema_versions, and dependency readiness. Readiness is true only after every mandatory adapter opens, verifies schema without mutation, and completes a bounded probe. Liveness reports process health only. Status derives storage claims from this descriptor and never uses hard-coded canonical-store claims.

Approved local assessment modes are memory and sqlite. Canonical scientific-record persistence is postgresql and requires an explicit DSN. It remains a separate dependency until an application workflow consumes it. Composition never substitutes another adapter after a configured PostgreSQL failure. Runtime owns adapter lifetime and closes each adapter exactly once.

## Failure and recovery

Startup failure emits actionable redacted diagnostics and leaves no listener/resource open. Shutdown closes server and repository. Restart reconstructs deterministic runtime from same settings. No implicit adapter fallback if configured store fails.

The bounded runtime validates loopback host, port, log level, and optional database path before serving. An explicit SQLite path is constructed and validated at startup and shared across requests; failure prevents readiness and listener startup. Without a path, each assessment receives a fresh in-memory repository and is explicitly temporary. PostgreSQL scientific records require an explicit DSN and are not silently selected for assessment storage. Request cancellation is unsupported. Uvicorn performs bounded process shutdown; operation-scoped adapter contexts release connections.

Startup and shutdown each use a 10-second default deadline. Failure to close emits a redacted operational error and exits nonzero. Configuration digest excludes secret values while binding setting names and normalized non-secret values.

### Settings and readiness

Settings are a strict immutable object built once from environment/CLI input. It contains environment name, bind host/port, storage adapter, SQLite path or PostgreSQL DSN reference, request deadline, collection/payload limits, retry policy for declared idempotent operations, log level, and enabled capabilities. Unknown keys and contradictory storage settings fail startup. Secrets are referenced, never copied into status output.

Construction order is settings validation, logging, repository construction, schema compatibility probe, application ports, API, then listener. Readiness becomes true only after required probes pass. Shutdown reverses construction order and is bounded; cleanup failure is logged without exposing secrets. Recovery is process restart from persisted canonical state. No in-memory queue or unfinished mutation is claimed recoverable.

## Acceptance and verification

Architecture/import boundary, composition factory, invalid configuration, real request, startup/shutdown/restart evidence. Existing WP-3.1/3.2 records apply only to bounded scope; no new run claimed.

## Startup and shutdown state model

Runtime states are CREATED, STARTING, READY, STOPPING, STOPPED, and FAILED. Only READY serves application routes. Startup validates settings, configures redacted logging, constructs the adapter, and probes its schema. Failure closes constructed resources, sets FAILED, and opens no listener.

Shutdown stops admission, lets an in-flight repository transaction finish or roll back within the deployment bound, closes adapters, and sets STOPPED. Restart constructs a new runtime from settings. PHARMA_HOST remains loopback; PHARMA_DATABASE selects local SQLite assessment persistence; PHARMA_POSTGRES_DSN enables canonical scientific-record storage only for an explicit use case. Conflicting selection is a configuration error.
