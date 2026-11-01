# WP-4.3 evidence provenance and reconstruction

Status: **IMPLEMENTED / VERIFIED (bounded reconstruction contract)**. Scientific records retain technical source classification, source identity/version through `SourceMetadata`, acquisition time, technical locator, calculation method/version, parameters, assumptions, input lineage, and quality flags. Derived records enforce required reconstruction metadata and a canonical digest for each input. An explicit in-memory `MethodRegistry` resolves trusted functions by exact method ID and version, refuses missing or changed inputs and unavailable method versions, and does not execute code from stored records. It returns typed output plus a canonical SHA-256 digest; callers can supply an expected digest and receive `digest_mismatch` if reconstruction differs. This demonstrates deterministic mechanism behavior on synthetic fixtures only, not scientific validity.

| Catalog clauses | Plan relationship | Observable behavior | Code and verification | Status |
|---|---|---|---|---|
| L02-S03-C02/C04; L03-S04-C01/C03; L02-S05-C01 | Step 6.3 provenance and Step 6.7 traceability; delegated WP-4.3 | Validate source metadata, timestamp, locator, method identity/version, parameters/assumptions and input links; execute only exact registered method versions; return failure status for malformed provenance, missing input, unknown method, method error, or digest mismatch. | `scientific_records.py`; `test_scientific_records.py`; SQLite typed round trip | IMPLEMENTED / focused VERIFIED; persistent tamper-evident storage remains open |

The registry is explicit and in-memory; method implementations remain trusted application code and records cannot define executable code. Canonical output serialization covers supported typed values. Input digests bind links to canonical typed record values and changed input content is rejected. The caller-supplied expected output digest is not yet persisted with records and there is no tamper-evident database storage. Source content SHA-256 is syntax-validated and persisted but content bytes are not acquired or rehashed. Acquisition, crawling, retrieval and external integrations are excluded. Governance and approval records remain separate and absent.

The delegated WP numbering differs from active plan Steps 5/6; neither plan nor boundary has been changed.

Current Windows focused run: the scientific-record and SQLite suites passed 31 tests with two POSIX-only skips. Full backend: 93 passed, seven skipped, 119 subtests passed; PostgreSQL integration was not exercised in this run.
