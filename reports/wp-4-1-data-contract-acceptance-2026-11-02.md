ï»¿# WP-4.1 scientific data-contract acceptance evidence

Date: 2026-11-02
Scope: task-supplied WP-4.1 checklist items 4.1.1â€“4.1.10 for the Pharmaceutical Expert System V3 repository.

## Authority and source lineage

The controlling Catalog requirements identity is **V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)**. The available carrier is `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`, SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; it is labeled a v1.0 content-identical reissue. Original v0.9 bytes were not located and equivalence is not independently verified.

The checked-in `docs/EXECUTION_PLAN.md` describes Steps 5 and 6 and has no WP-4.1 numbering or ten-item checklist. The ten items below are therefore attributed to the explicit task instruction, not to a missing `Executions.txt` or to the Plan text. The Plan calls stable data model/migration a Step 5 dependency for Step 6. A separate `docs/work-packages/WP-4.1-evidence-claim-integrity.md` uses the same WP number for another scope. This report executes only the task-authorized scientific-data-contract checklist; that independent package-numbering conflict remains unresolved.

Verified carrier clause references relevant as technical support are L01-S06-C01 (typed knowledge representation), L01-S02-C03 (honest capability limits), L02-S03-C02/C03 (provenance and uncertainty), L02-S04-C01 (preserving distinctions/no inferred merge), and L03-S04-C01/C03/C04 (identity, technical context, quality flags). Exact locator/text references are retained in `evidence/subplan_a/v3_working_baseline/catalog_to_professor_conformance_matrix.csv`. This mapping is limited to technical support and does not claim realization of the Professor behavior or full Catalog conformance.

## 4.1.1â€“4.1.10 disposition

| Item | Disposition and evidence |
|---|---|
| 4.1.1 Identifiers | Implemented: namespaced `ScientificRecord.id`, source namespace/external ID/version; stable ID and source metadata tests. |
| 4.1.2 Types and allowed values | Implemented: `RecordKind`, `RecordNature`, `MissingReason`, typed `Value`, supported source kinds and severities; rejection tests. |
| 4.1.3 Units/dimensions | Implemented, deliberately bounded: supported UCUM-compatible subset and dimension checking, with original values preserved; compatible/incompatible/unknown unit tests. |
| 4.1.4 Missing semantics | Implemented: nine missing/censored reasons, explicit censor limits/units; tests preserve missing vs numeric zero and exercise censored metadata. |
| 4.1.5 Provenance fields | Implemented as contract fields: source identity/digest, provenance links, method/version, acquisition timestamp, locator, parameters, assumptions and supersession. Derived record requirements are validated. Durable capture/retrieval is outside this package. |
| 4.1.6 Source/version metadata | Implemented: namespace, external ID, version, title, URI, SHA-256 and record version/supersedes; required/invalid metadata tests. No licensing or permitted-use metadata/workflows are in scope. |
| 4.1.7 Validation rules | Implemented at domain construction/codec boundary; API review endpoint decodes and validates the same contract and returns HTTP 400 for malformed records. |
| 4.1.8 Duplicate detection | Implemented as classification only: exact digest, same source/version, distinct source version, caller-indicated probable semantic match (review required), no match. No automatic merging. |
| 4.1.9 Data-quality flags | Implemented as structured code/severity/detail and exposed by review response; malformed flag tests. |
| 4.1.10 Invalid/incomplete tests | Implemented and verified. Domain tests cover malformed IDs/metadata/types/units/missingness/derived lineage/duplicates/flags; API integration tests cover valid review, missing and censored values, quality/source metadata, invalid record and duplicate required-input names. |

## Implementation and observable path

The retained implementation is `backend/src/pharma_expert/domain/scientific_records.py`; `backend/src/pharma_expert/infrastructure/scientific_record_codec.py` maps API JSON to/from those domain types; `backend/src/pharma_expert/application/scientific_review.py` performs caller-directed required-input completeness reporting; `/api/v1/scientific-records/review` in `backend/src/pharma_expert/api/app.py` is the main application/API path. This route reports structural validity limits and does not perform scientific evaluation. It uses the existing composition runtime and does not persist scientific records.

Existing dirty work had added create/read/list scientific-record endpoints and repository/schema changes. Those endpoints would pull WP-4.2 persistence into this WP-4.1 gate; they were removed from the API path for this bounded task. Existing repository and persistence code/tests remain untouched by this scope report, but none is credited as WP-4.1 acceptance evidence. Optional licensing/permitted-use fields found in the dirty baseline were removed from the domain and tests because active `docs/DECISIONS.md` and Plan scope explicitly prohibit such metadata.

## Verification

Environment: Windows, Python 3.14.

| Command | Outcome |
|---|---|
| `python -m unittest discover -s backend/tests -p test_scientific_records.py -v` | PASS, 13 tests. |
| `python -m unittest discover -s backend/tests -p test_scientific_review.py -v` | PASS, 4 tests; API integration exercised via FastAPI TestClient. |
| `$env:PYTHONPATH=(Resolve-Path 'backend/src').Path; python -m unittest discover -s backend/tests -v` | PASS, 109 tests, 7 skipped. Five PostgreSQL tests skipped because `PHARMA_TEST_POSTGRES_DSN` is unset; two POSIX file-permission tests skipped because POSIX modes are unavailable on Windows. |
| `python -m ruff check ...` | Not run: Ruff unavailable (`No module named ruff`). |
| `python -m mypy ...` | Not run: Mypy unavailable (`No module named mypy`). |
| `git diff --check` | PASS, exit 0; Git emitted only LF-to-CRLF notices for dirty files. |
| `node --test frontend/tests/*.test.mjs` | Exit 0 but discovered 0 tests; no test coverage claim. |
| `npm run typecheck` | PASS, exit 0. |
| `npm run build` | PASS, production Vite build. |
| PostgreSQL-specific integration | Skipped: `PHARMA_TEST_POSTGRES_DSN` is unset; no configured database environment demonstrated. |

## Gate and limits

**WP-4.1 software acceptance gate: PASS** for the explicitly task-supplied ten scientific-data-contract items. This decision is based on code and software tests only. Contract shape, completeness review, and test success do not establish scientific validity, independent specialist review, formal owner acceptance, or full Pharmaceutical Professor identity/capability realization. WP-4.2 persistence and WP-4.3 evidence-provenance implementation/acceptance are not claimed. The separate WP-4.1 evidence-claim-integrity package scope conflict remains open.
