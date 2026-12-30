# WP-4.1 scientific data contracts

Status: **IMPLEMENTED; software acceptance gate PASS for task-supplied items 4.1.1–4.1.10**. This is a code/test gate only. It is not specialist acceptance, independent scientific validation, or a claim of autonomous Professor capability.

Scope authority: the user task supplies the ten WP-4.1 acceptance items. The checked-in `docs/EXECUTION_PLAN.md` defines Steps 5 and 6, does not contain a WP-4.1 checklist, and calls stable data model/migration a Step 5 dependency for Step 6. Therefore the ten-item numbering is recorded as task-supplied, not attributed to that file. A separate local evidence-claim-integrity document also uses WP-4.1; its numbering conflict remains documented, while this execution is bounded to the explicitly authorized scientific-data-contract checklist.

This package defines extensible in-memory contracts for scientific records and resources. Validation checks structural and technical consistency only; schema tests do not establish scientific validity. Development, demonstration and automated-test fixtures remain synthetic. The owner-approved clinical scope expansion permits future patient-specific workflows, but this bounded package does not implement or authorize real patient-data processing; that remains gated by the applicable technical safeguards.

## Contract conventions

- `ScientificRecord.id` is a stable internal, namespaced identifier (`kind:opaque-id`). Record kinds cover projects, molecules, substances, formulations, studies, samples, experiments, resources, observations, and derived records. `SourceMetadata` carries a separate `namespace`, `external_id`, and `version`; external identifiers are never assumed globally unique.
- Enums constrain record kind and nature. `RecordNature` distinguishes measured, observed, prediction, model output, calculation, expert judgment, and resource. `values` are explicitly typed as finite `Decimal`, string, boolean, `Quantity`, or `MissingValue`.
- `Quantity` requires a UCUM-compatible code from the currently supported bounded unit subset and a matching dimension. Preserve original value/unit when normalization occurs. Extend the unit mapping deliberately as new disciplines require it; unknown units fail validation. No implicit conversion is performed.
- `MissingValue.reason` distinguishes unknown, not measured, not applicable, below/above quantification limit, below/above detection limit, withheld, and invalid. Censored values require an explicit limit and unit; none of these states becomes zero.
- `SourceMetadata` holds source namespace, external ID, source version/title, optional URI/content SHA-256, `ProvenanceLink` links input/source records. Derived records require source links and a method version and carry parameters and assumptions. `supersedes` links a correction/version without mutating its predecessor.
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
| 4.1.10 Automated invalid/incomplete tests | Implemented / VERIFIED | Fresh full backend suite: 109 tests, 7 skipped (5 PostgreSQL DSN unavailable; 2 POSIX-only on Windows). This package adds API review integration; persistence tests are existing adjacent behavior, not WP-4.1 deliverables. |

## Boundaries and later work

`POST /api/v1/scientific-records/review` decodes a contract, applies caller-specified completeness checks, and returns explicit missing inputs, source identity/version, quality flags, and a structural-validity limitation. It rejects malformed records and duplicate required-input names. It performs no scientific evaluation. Contract provenance fields describe the record shape only; durable persistence is outside this package and assigned to adjacent Step 5 work. WP-4.2 persistence and WP-4.3 evidence-provenance scope were not implemented or accepted here.

Catalog traceability: the controlling V3 requirements identity is **V2 Project Catalog v1.0 content reissue**, owner-approved on 2026-11-06 and recorded in `docs/DECISIONS.md`; carrier SHA-256: `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`. Do not use the older v0.9 identity as the active V3 baseline. Relevant clauses and exact source locators are mapped in `docs/CATALOG_TO_PROFESSOR_IMPLEMENTATION_CONFORMANCE_MATRIX.md` and the existing source register. Relevant clauses include L01-S06-C01 (typed knowledge representation), L01-S02-C03 (honest limits), L02-S03-C02/C03 (provenance and explicit uncertainty), L02-S04-C01 (conflict preservation/no auto-merge), and L03-S04-C01/C03/C04 (identity, technical context, quality flags). Reuse the owner-accepted semantic-traceability baseline; this package does not reopen or duplicate it. Mapping supports the bounded technical contract and does not claim that broader Professor behavior is realized.
