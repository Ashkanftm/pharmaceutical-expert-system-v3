# TS-V3-PERSISTENCE — SQLite and PostgreSQL Adapters

> **Scope reconciliation note (2026-12-21):** WP-4.2's existing SQLite/PostgreSQL contracts do not establish patient-data security, isolation, access-control, encryption, audit, or retention guarantees. The owner expanded intended scope but did not promote these capabilities. This persistence is not patient-data ready; reconcile and verify data protection before clinical workflows.

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-4.2; Plan Phase 5

## Approved choice and scope

PostgreSQL is canonical relational store; SQLite is local/test adapter. This does not change application local default. PostgreSQL construction requires explicit PHARMA_POSTGRES_DSN. Integration checks require explicit test DSN and isolated disposable schema. Shared neutral codec is used; no adapter-to-adapter import.

## Schema and lifecycle

Versioned schema initialization is idempotent on fresh/empty stores. Required columns, IDs and sole-primary-key constraints are verified. Unknown/incompatible layouts reject without modification; no migration from unknown historic layouts is claimed. Create/read round-trip preserves typed values, missingness, provenance, quality flags and lineage. Unique IDs reject duplicates. Transactions roll back partial writes.

Scientific records use the single neutral scientific-record codec in both SQLite and PostgreSQL. Canonical JSON has sorted compact keys and preserves Decimal, Quantity, MissingValue, timestamps, enums, provenance, parameters, and quality flags. PostgreSQL schema version 2 permits only the implemented version-1 to version-2 addition of the expected output digest; unknown versions and layouts fail without mutation. No adapter-specific second serialization is permitted.

Insertion is create-only. Concurrent duplicate insertions have one database winner and map to DuplicateRecordError. Operations own their transaction unless invoked through the explicit transaction context; exceptions roll back. Connectivity maps to StorageUnavailableError. Schema and stored-data integrity failures remain validation errors and never trigger fallback. Repository mutations have no internal retry.

### Canonical representation and compatibility

The neutral scientific-record codec is the canonical persistence boundary. It emits UTF-8 JSON with sorted object keys, compact separators, lowercase enum values, decimal values as strings, timezone-aware ISO 8601 timestamps, and explicit tagged representations for Decimal, Quantity, and MissingValue. Schema version 2 adds `envelope_sha256`, which covers the canonical `created_at` and `supersedes_id` metadata and detects accidental metadata changes. `payload_sha256` covers the exact canonical payload bytes. Readers retain compatibility with version 1 envelopes and legacy flat rows; new writes use version 2. These unkeyed digests detect corruption but do not establish authorship or resist an attacker who can rewrite a record and its digests.

Unknown major versions fail with incompatible_schema without mutation. Unknown domain fields fail closed. Migration is an explicit transaction between named versions, preserves the source backup and audit event, verifies record counts and hashes, and rolls back on failure. Ordinary reads and writes never trigger migration.

Create rejects duplicate record_id and record_version. Supersession inserts the successor and link in one transaction and never edits the predecessor. Compare-and-swap requires the expected current version. SQLite and PostgreSQL must pass the same codec conformance fixtures before workflow acceptance.

The adapter stores canonical serialized payload, serialization schema version, record ID/version, record kind, source identity/version, creation timestamp, and payload SHA-256. The payload is authoritative for lossless reconstruction; indexed columns support lookup and must agree with decoded payload. A mismatch is integrity_error and returns no record. Create is one repository transaction: validate and encode, insert payload and indexes, then commit. Append an A-15 event in that same transaction only when a shared transactional adapter is configured; otherwise do not claim atomic record-plus-audit durability, and protected state changes remain unavailable. Duplicate stable ID/version is conflict; identical replay may be treated as success only when command deduplication is explicitly implemented and digest matches.

Repository operations are create, get(id, version?), bounded cursor list, and explicit successor creation. There is no implicit update or delete. Unknown schema, digest mismatch, corrupt payload, or broken lineage fails closed. SQLite and PostgreSQL must pass the same repository conformance suite. PostgreSQL is the canonical relational choice; SQLite is the local/test adapter. No fresh PostgreSQL runtime parity is established by the existing record. Retention is preserve-by-default for scientific records; deletion and archival remain unavailable until specified and implemented.

## Failure and security

Store outage fails closed; do not silently fall back across stores. Connections close on normal and exception paths. DSN/password are secret and never logged. No automated retention/deletion, encryption, backups or ACL guarantees are introduced.

The assessment HTTP runtime currently composes SQLite or memory and does not use the canonical PostgreSQL scientific-record adapter. Status must describe the selected adapter and must not imply PostgreSQL durability. Canonical adapter integration is Phase 3 work gated by the repository contract and startup probe.

## Verification and evidence

SQLite migration, round-trip/reopen, duplicate, invalid, rollback, incompatible schema, and protocol tests. PostgreSQL checks only with explicitly configured DSN. WP-4.2 evidence includes a historical live PostgreSQL run and a later Windows run with PG skipped; those are separate. No fresh run claimed.

## Adapter lifecycle and compatibility contract

Composition selects exactly one adapter per use case. Startup opens the configured store, verifies the recognized schema version and constraints, and becomes ready only after the probe succeeds. An unavailable configured store fails startup or readiness and never selects another adapter.

Canonical serialization uses scientific_record_codec with deterministic key ordering and tagged Decimal, Quantity, and MissingValue values. Adapters round-trip the same domain value and reject unknown fields or codec versions. Schema changes require an explicit transactional forward migration, recorded version, and compatibility test; unknown or newer versions fail without mutation. Automatic downgrade is prohibited.

Create is atomic and identifier-unique; read does not mutate. Failed serialization, constraint, connection, or commit rolls back the operation. Retry is allowed only before commit for a classified transient failure, is bounded by the work package, and reuses the identifier. Retention, deletion, backup, encryption, and external replication remain outside the local release contract.
