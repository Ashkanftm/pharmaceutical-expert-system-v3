# TS-V3-EVIDENCE — Provenance and Reconstruction

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-4.3; Plan Phase 6

## Contract

Records preserve source identity/version/hash, acquisition timestamp, technical locator, method/version, parameters, assumptions, input lineage and quality flags. Reconstruction resolves trusted application code by exact method ID/version; stored records never execute code. Canonical typed serialization and input hashes detect changed inputs. Expected output digest mismatch is explicit.

## Limits, errors and acceptance

Missing/changed input, unavailable method, malformed provenance, method error or digest mismatch returns typed failure. Method registry is explicit/in-memory. Source bytes are not acquired/rehashed by this contract; durable tamper-evident events are A-15; caller expected output digest is not persisted. Verify exact method resolution, deterministic output digest, changed input, unknown method and error path using synthetic records. Existing WP-4.3 evidence is bounded; no new run claimed. Reconstruction also verifies input mapping identity, rejects malformed input objects and non-callable registered methods, and validates explicitly supplied expected digests even when empty. These structural checks do not establish scientific validity.

## Reconstruction record contract

A request names the target record, exact method ID/version, ordered input IDs and digests, parameters, assumptions, and optional expected digest. Resolution fails for missing input, changed digest, unavailable method/version, or incomplete provenance. The registry returns trusted code by exact identity; stored text is never executed.

Success returns the typed record, canonical output digest, input digest set, method identity, and limitations. Digest mismatch is an explicit comparison result, not scientific validation. Repeating identical versioned inputs and method must produce the same digest or an explicit reproducibility failure.

### Shared provenance and audit event model

A provenance reference contains source namespace/ID/version, content hash when available, acquisition time, technical locator, input role, and the record version that consumed it. A computation reference adds method ID/version, configuration digest, ordered input record IDs/digests, assumptions, environment/build identity, output record ID/digest, and limitations. Missing optional source bytes are explicit and prevent any claim that the source was reverified.

Material create, successor, assessment, reconstruction, authorization, export, and failure events use an A-15 technical event: event ID, monotonic sequence within the store, UTC timestamp, technical actor/principal when available, operation, resource refs, correlation ID, authorization-decision ref, previous event hash, canonical payload hash, method/config version and outcome. Audit events exclude scientific payloads and secrets. Hash chaining detects alteration; it is not a legal audit guarantee. Event append and the material state mutation share one transaction where the adapter supports both; otherwise the capability remains unavailable rather than creating unaudited protected state.

Retention for scientific records, provenance and A-15 events is preserve-by-default. No deletion, archival expiry, backup, encryption-at-rest or disaster-recovery guarantee is claimed until implemented and verified. Recovery for the initial local scope is restart plus repository integrity/schema probes and reconstruction from committed canonical records. Corrupt or incompatible state is quarantined from reads and reported; it is never silently repaired.
