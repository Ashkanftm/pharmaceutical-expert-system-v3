# WP-4.1 scientific data contracts

Status: **PARTIAL**. The bounded contract has focused test evidence; application/API integration remains open.

This package defines extensible in-memory contracts for scientific records and resources. Validation checks structural and technical consistency only; schema tests do not establish scientific validity. Use synthetic data within the V3 local, non-clinical educational boundary.

## Contract conventions

- `ScientificRecord.id` is a stable internal, namespaced identifier (`kind:opaque-id`). Record kinds cover projects, molecules, substances, formulations, studies, samples, experiments, resources, observations, and derived records. `SourceMetadata` carries a separate `namespace`, `external_id`, and `version`; external identifiers are never assumed globally unique.
- Enums constrain record kind and nature. `RecordNature` distinguishes measured, observed, prediction, model output, calculation, expert judgment, and resource. `values` are explicitly typed as finite `Decimal`, string, boolean, `Quantity`, or `MissingValue`.
- `Quantity` requires a UCUM-compatible code from the currently supported bounded unit subset and a matching dimension. Preserve original value/unit when normalization occurs. Extend the unit mapping deliberately as new disciplines require it; unknown units fail validation. No implicit conversion is performed.
- `MissingValue.reason` distinguishes unknown, not measured, not applicable, below/above quantification limit, below/above detection limit, withheld, and invalid. Censored values require an explicit limit and unit; none of these states becomes zero.
- `SourceMetadata` holds source namespace, external ID, source version/title, optional URI, and optional content SHA-256. `ProvenanceLink` links input/source records. Derived records require source links and a method version and may carry parameters and assumptions. `supersedes` links a correction/version without mutating its predecessor.
- `QualityFlag` is a structured code, severity (`info`, `warning`, `error`), and detail. Flags are additive and non-destructive; raw source values remain represented in the contract.

## Validation and duplicate assessment

Stable IDs, source metadata, enumerations, value names, finite numeric values, units/dimensions, censored limits, provenance links, derived-record method metadata, supersession references, digest syntax, and quality flags are validated on construction. Exact content digest matches classify as `exact_content`; matching source namespace/external ID/version as `same_source_version`; same source identifier with different version as `distinct_version`. A caller-supplied probable semantic match is flagged `probable_semantic` with review required. Uncertain matches are never merged. Other pairs are `no_match`.

## WP-4.1 completion matrix

| Step | Status | Evidence |
| --- | --- | --- |
| 4.1.1 Identifiers | Implemented | Stable IDs and source-scoped external identity in `ScientificRecord`, `SourceMetadata`; identifier tests. |
| 4.1.2 Types and allowed values | Implemented | Enums and typed values; invalid enum/value tests. |
| 4.1.3 Units and dimensions | Implemented, bounded | UCUM-compatible subset and dimensional checks; incompatible/unknown unit tests. |
| 4.1.4 Missingness | Implemented | Nine explicit states; censored limit requirements and preservation tests. |
| 4.1.5 Provenance fields | Implemented | Source metadata and input links; derived method identity/version, timestamp, locator, parameters and assumptions enforced. |
| 4.1.6 Source/version metadata | Implemented | Namespace, external ID, version, title, URI, digest; supersession relation tested. |
| 4.1.7 Validation | Implemented | Construction-time structural/technical validation and rejection tests. |
| 4.1.8 Duplicate detection | Implemented as assessment rules | Exact digest, source/version, semantic-review and distinct-version classification tests. No auto-merge. |
| 4.1.9 Quality flags | Implemented | Machine-readable code/severity/detail; validation test; flags are non-destructive. |
| 4.1.10 Automated invalid/incomplete tests | Implemented / VERIFIED | The current focused scientific-record and SQLite suite passed 31 tests, with two POSIX-only skips on Windows; it covers derived input and method requirements. |

## Boundaries and later work

WP-4.1 contracts are implemented and focused verified at the bounded data-contract level; scientific-record API/workflow integration is not implemented or demonstrated. The existing FastAPI composition test exercises the separate assessment workflow and does not establish scientific-record integration. Persistence is handled separately by WP-4.2. It does not add resource scanning, source acquisition, digest/extraction, OCR/PDF parsing, article discovery/crawling, retrieval, indexing, embeddings, or ingestion. WP-4.3 provides a separate in-memory registered reconstruction mechanism; it does not imply ingestion or scientific validation. External legal, licensing, permitted-use, authority, and governance decisions remain outside system workflows and metadata under the V3 boundary.

Catalog traceability: controlling requirements identity is V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01), recorded in `docs/DECISIONS.md`. Apply matching clauses from the identified v1.0 content-reissue carrier only where IDs/content demonstrably match; the original v0.9 bytes and equivalence remain unverified. Relevant clauses and exact source locators are mapped in `docs/CATALOG_TO_PROFESSOR_IMPLEMENTATION_CONFORMANCE_MATRIX.md` and the source CSV. WP-4.1 implements technical data-integrity and scientific provenance/quality contract concerns within the V3 boundary; this does not claim full Catalog coverage or scientific acceptance.
