# Phase 2 Wave 16 checkpoint — 2026-11-29

## Authority and status

V2 Project Catalog v1.0 (`87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`) controls requirements; D02 rev15.13 controls architecture; D04 retains its controlling-record status; adopted Main Execution Plan rev1.1 controls sequence. V3 remains local, non-clinical educational/presentation use, synthetic data only, no identifiable patient data, clinical recommendations/validation claims, or external owner-handled governance workflows.

Wave16 source review and candidate design evidence are performed and structurally validated. Phase 2 Stage 1 remains IN_PROGRESS. These records are not semantic acceptance, runtime evidence, or release evidence. Contracts remain `NOT_ASSIGNED`, `DESIGNED`, `NOT_RUNTIME_ACCEPTED`; cases remain `NOT_RUN` / `NOT_ACCEPTED`.

## Wave16 source decisions

Each row below gives one-based D02 reverse data position and 1-based Catalog v1.0 DOCX body paragraph. Exact source text was compared with D02 and found within the listed paragraph. All 20 are reverse-only (no same-ID forward entry); clause-level component and AT counts are zero, so no component assignment is inferred. Physical CSV line number is data position + 1 due to the header.

| Data position | Catalog paragraph | Source ID | Disposition | Rationale |
|---:|---:|---|---|---|
| 238 | 224 | L01-S01-C06-O06 | NOT_APPLICABLE / HEADING | “A. Scientific Scope — Molecule-to-Market Lifecycle” is a heading, not an independent obligation. |
| 239 | 225 | L01-S01-C06-O07 | APPLICABLE | Candidate scope begins before testing; therapeutic activity is a hypothesis, not an established finding. |
| 240 | 225 | L01-S01-C06-O08 | APPLICABLE | Educational output distinguishes preliminary potential from established fact and records uncertainty. |
| 241 | 225 | L01-S01-C06-O09 | APPLICABLE | Lifecycle endpoint is bounded to ten years after market entry. |
| 242 | 226 | L01-S01-C06-O10 | TRACE_ONLY | Lifecycle-stage introductory lead-in; operative stage list and qualifications are in following units. |
| 243 | 226 | L01-S01-C06-O11 | APPLICABLE | Stage model allows overlap, recurrence, and parallel work; no fixed sequence is imposed. |
| 244 | 227 | L01-S01-C06-O12 | APPLICABLE | Stage one: initial molecule assessment and therapeutic-potential demonstration as synthetic educational content. |
| 245 | 228 | L01-S01-C06-O13 | APPLICABLE | Stage two: drug-like property characterization and optimization. |
| 246 | 229 | L01-S01-C06-O14 | APPLICABLE | Stage three: ADME and druggability assessment. |
| 247 | 230 | L01-S01-C06-O15 | APPLICABLE | Stage four: preclinical studies and safety assessment without asserting safety. |
| 248 | 231 | L01-S01-C06-O16 | APPLICABLE | Manufacturing, quality control, and investigational-product preparation are educational topics; no execution or release action. |
| 249 | 232 | L01-S01-C06-O17 | APPLICABLE | Phase I is a lifecycle topic; no patient-specific advice or clinical action. |
| 250 | 233 | L01-S01-C06-O18 | APPLICABLE | Phase II is a lifecycle topic; no patient-specific advice or clinical action. |
| 251 | 234 | L01-S01-C06-O19 | APPLICABLE | Phase III is a lifecycle topic; no patient-specific advice or clinical action. |
| 252 | 235 | L01-S01-C06-O20 | APPLICABLE | Regulatory evaluation/marketing authorization are educational topics; no authority action is interpreted or decided. |
| 253 | 236 | L01-S01-C06-O21 | APPLICABLE | Pharmacoeconomic assessment and market access are topics; no access or reimbursement decision. |
| 254 | 237 | L01-S01-C06-O22 | APPLICABLE | Commercial manufacturing and market launch are topics without operational execution. |
| 255 | 238 | L01-S01-C06-O23 | APPLICABLE | Post-market monitoring through year ten is an educational topic, not real-world surveillance. |
| 256 | 239 | L01-S01-C06-O24 | APPLICABLE | Interdisciplinary knowledge domains are identified while separating science from authorization/economic access. |
| 257 | 239 | L01-S01-C06-O25 | TRACE_ONLY | Opening fragment of a four-part distinction; retained with O26–O28 context, not atomized alone. |

Counts: 20 decisions = 17 applicable, 2 trace-only, 1 not applicable. Each applicable ID has exactly one atom, contract, and case with stable ID equality; trace/NA IDs have no dependent records. Each Wave16 contract has `Primary_Component=NOT_ASSIGNED`, blank supporting components, and an issue noting Step30 is not started. Cases are `NOT_RUN` / `NOT_ACCEPTED`.

## Count reconciliation and preservation

Current exact rows: P2-28 full dispositions 865; P2-28 reviewed overlay 313 (260 APPLICABLE, 49 TRACE_ONLY, 4 NOT_APPLICABLE); full P2-29 contracts 725; P2-29 reviewed overlay 254; full P2-34 cases 725; P2-34 reviewed overlay 254. Summary JSON reports the same 725 full obligations/cases and reviewed 313/260/49. Full source scopes are 725 APPLICABLE, 81 TRACE_ONLY, 59 NOT_APPLICABLE.

Wave15 checkpoint stated 293 reviewed (243/47/3) and 721 full atoms/cases. Adding Wave16’s 17 applicable IDs to 721 implies 738 if prior full membership is unchanged; current full count is 725, a 13-row discrepancy. Current full dispositions contain one atom ID per APPLICABLE source and none for trace/NA, so 725 is internally consistent. The 13 Wave15 reviewed IDs still match final 12/5/3 classifications. No saved Wave15 pre-change full source snapshot was found to identify which earlier unreviewed classifications account for the gap. This discrepancy is unresolved; no counts or source rows were edited to force reconciliation.

No Wave14/Wave15 pre-wave overlay snapshot exists in the current Git index. Checkpoint files are present as untracked workspace evidence, so Git baseline comparison cannot prove historical byte preservation. The six legacy mismatch IDs remain as previously documented: L01-S02-C01-O01/O02, C02-O01/O02, C03-O01/O02. Wave16 runner guard checks exact current membership, dispositions, dependent-record cardinality, component state, and test state, and refuses duplicate authoring.

## Row numbering reconciliation

Wave16 occupies reverse data positions 238–257. Runner output labels these `first_reverse_row=239` through `last_reverse_row=258`, following the established source data-position convention; physical CSV lines are 239–258 because line 1 is the header. Builder `Source_Span` strings have their own offset and record D02 reverse rows 239–258. These conventions are distinguished; prior source spans were not rewritten. Independent ordered lookup finds next uncovered O26 at data position 258, reported by the runner as reverse row 259.

## Verification

- `python -X utf8 tools/phase2_wave16.py`: exit 0, verification-only/refuse-authoring; 20 sources, 17/2/1, 17 atoms/contracts/cases; next O26 row 259.
- `python -X utf8 -m unittest tools/test_phase2_closure_workflow.py`: exit 0; 16 tests passed.
- `python -X utf8 tools/validate_phase2_closure.py`: exit 0; `STRUCTURAL_AND_SOURCE_MECHANISM_PASS`; Step39 `NOT_EVALUATED`; 865 sources, 725 atoms, 313 reviewed (260 applicable, 49 trace-only; direct overlay count has 4 NA).
- `git diff --check -- tools/phase2_wave16.py evidence/p2_01 reports/latest_task_report.md tools/test_phase2_closure_workflow.py`: exit 0. Whole-worktree `git diff --check` returns 2 for existing EOF blank lines in unrelated README.md and docs/DECISIONS.md; left unchanged.
- Builder had already run before closeout; it was not rerun because no source or generated CSV was changed.

SHA-256 hashes:

| Artifact | SHA-256 |
|---|---|
| P2-28_SOURCE_UNIT_DISPOSITIONS.csv | `21b98da7de4d1264f9ab972ac6b68ff55e5b6653277acb560dd90a69569e8a0d` |
| P2-28_REVIEWED_DECISION_OVERLAY.csv | `42d17d4283c0bf5adcfae7aba50a051c05817d96cf68fd0374b97ccbfc22724e` |
| P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv | `0746cd7b688c969c8187e2b56e8f655c6ca137eab6d2de9e69e63dd8ebecfb84` |
| P2-29_REVIEWED_ROW_OVERLAY.csv | `b0b519a8a1ddc665c5f198d8f4de506d0d6f3f68f4de506ecb1f3ab9831ca8c7e0` |
| P2-34_DESIGN_VERIFICATION_CASES.csv | `1cb5b139bfb4ecdebc9811d1d845234b5bb044520373297e0fe794abf36db1e8` |
| P2-34_REVIEWED_ROW_OVERLAY.csv | `1bf139964a8e5433e7bbf59b23e967759ef529803cbbab1776d82a07307d50d6` |
| P2-PHASE2-CLOSURE-SUMMARY.json | `c014c4a20f0117e437feb5d73ddb2c0e64a538c346d18917fe7e66f72ac43ad7` |

## Remaining status

Step30 NOT_STARTED. Step35 NOT_STARTED. Step39 NOT_EVALUATED. Stage2 NOT_STARTED. Runtime acceptance NOT_ACCEPTED. Semantic acceptance NOT_ACCEPTED. Phase2 closure NOT_STARTED / NOT_ACCEPTED. Stage1 remains IN_PROGRESS; next source is O26.


## Final verification and hashes — 2026-11-29

See the appended AI report v1.2 for exact current artifact SHA-256 values and command exit codes. Final verified state: 20 Wave16 units; 17 applicable, 2 trace-only, 1 heading/NA; full population 725/81/59; reviewed 313=260/49/4; contracts/cases 725 each; reviewed P2-29/P2-34 overlays 254 each. O06 is HEADING at Catalog paragraph 224, D02 reverse row 239. D02 rows O06–O25 are 239–258; the next uncovered unit is O26 row259. The historical aggregate difference from Wave15 721/86/58 is unresolved by ID because no pre-Wave15 snapshot exists. No historical rows were rewritten.

