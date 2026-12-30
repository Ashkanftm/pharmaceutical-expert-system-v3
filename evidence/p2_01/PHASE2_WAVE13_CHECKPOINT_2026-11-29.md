# Phase 2 Wave 13 checkpoint — 2026-11-29

## Authority and bounded status

V2 Project Catalog v1.0 is the sole requirements baseline (SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`); D02 rev15.13 controls architecture and technical direction; D04 retains its recorded status and approval discrepancy; adopted Main Execution Plan rev1.1 controls sequence only. The V3 boundary remains local, non-clinical educational/presentation use with synthetic data, no patient identifiers, no clinical recommendation/validation claims, and no external governance workflows.

**Wave 13 status: COMPLETED for bounded source authoring and structural/source-mechanism verification only.** All 20 consecutive units at D02 reverse rows 179–198 were reviewed. This does not establish semantic acceptance, runtime verification, Step 39 readiness, or Phase 2 closure. Cases remain `NOT_RUN` / `NOT_ACCEPTED`; component assignments remain pending Step 30 and no unit-level AT assignments were made.

## Exact source dispositions and design evidence

Catalog v1.0 exact source text and paragraph matches, D02 reverse identity/status, same-ID forward presence/absence, clause-level component and AT counts, and source-specific rationale/oracle evidence were recorded for every row in P2-28. No clause-level component or AT assignment was inferred for C04. The source-specific measurable design outcomes are recorded with the corresponding contracts and cases.

| D02 reverse row | Source ID | Disposition |
|---:|---|---|
| 179 | L01-S01-C04-O19 | APPLICABLE |
| 180 | L01-S01-C04-O20 | APPLICABLE |
| 181 | L01-S01-C04-O21 | APPLICABLE |
| 182 | L01-S01-C04-O22 | TRACE_ONLY |
| 183 | L01-S01-C04-O23 | APPLICABLE |
| 184 | L01-S01-C04-O24 | APPLICABLE |
| 185 | L01-S01-C04-O25 | APPLICABLE |
| 186 | L01-S01-C04-O26 | APPLICABLE |
| 187 | L01-S01-C04-O27 | TRACE_ONLY |
| 188 | L01-S01-C04-O28 | APPLICABLE |
| 189 | L01-S01-C04-O29 | TRACE_ONLY |
| 190 | L01-S01-C04-O30 | APPLICABLE |
| 191 | L01-S01-C04-O31 | TRACE_ONLY |
| 192 | L01-S01-C04-O32 | APPLICABLE |
| 193 | L01-S01-C04-O33 | TRACE_ONLY |
| 194 | L01-S01-C04-O34 | APPLICABLE |
| 195 | L01-S01-C04-O35 | APPLICABLE |
| 196 | L01-S01-C04-O36 | APPLICABLE |
| 197 | L01-S01-C04-O37 | APPLICABLE |
| 198 | L01-S01-C04-O38 | TRACE_ONLY |

The 14 applicable IDs each have exactly one population-wide candidate atom/contract, one case, and one row in each P2-29/P2-34 reviewed overlay. The six TRACE_ONLY IDs O22, O27, O29, O31, O33, and O38 have no full atom/case rows. O39 is the next unreviewed source (reverse row 199): it is APPLICABLE and is correctly present in the population-wide full atom/case registers with `Primary_Component=A-04`, but absent from both P2-29 and P2-34 reviewed-row overlays until reviewed. This distinction is intentional; O39 is not deleted or reclassified.

## Reconciliation, historical discrepancies, and verification

Current population: 865 source dispositions (733 APPLICABLE, 75 TRACE_ONLY, 57 NOT_APPLICABLE); 253 reviewed source units (221 applicable, 32 trace-only); 733 full atom and 733 full case rows. Every applicable source has an atom and case. The prior 734-to-733 row-count change is recorded as an unexplained historical count delta; current records reconcile, and no data loss is inferred. The six legacy IDs L01-S02-C01-O01/O02, C02-O01/O02, and C03-O01/O02 remain in the P2-28 reviewed decision overlay but absent from P2-29 and P2-34 reviewed overlays; all six mismatches remain open and were not repaired.

Checks performed on 2026-11-29:

- `python -X utf8 -m unittest tools/test_phase2_closure_workflow.py` — passed, 14 tests.
- `python -X utf8 tools/validate_phase2_closure.py` — `STRUCTURAL_AND_SOURCE_MECHANISM_PASS`; Step 39 `NOT_EVALUATED`.
- Read-only CSV UTF-8 parsing, header/row shape, exact 865-row reverse order/text reconciliation, disposition reconciliation, Wave 13 mapping and candidate/overlay cardinalities — passed.
- Current summary hash verification for every listed artifact, including P2-30, P2-35, and P2-36 — all 11 hashes match. `generated_on` is `2026-11-29`, consistent with runtime-date generation.
- Scoped `git diff --check` for the two edited tools and this report/checkpoint — passed.

The current summary reports 865 reverse, 294 forward, 571 reverse-only, 733 applicable, 75 trace-only, 57 not applicable, 253 reviewed and 733 atoms/cases. The six prior Wave 12 artifact hashes are superseded by the new Wave 13 review overlays and builder regeneration; the current summary hashes above are authoritative for the current generated artifacts.

**Next Stage 1 source: L01-S01-C04-O39, D02 reverse row 199.**
