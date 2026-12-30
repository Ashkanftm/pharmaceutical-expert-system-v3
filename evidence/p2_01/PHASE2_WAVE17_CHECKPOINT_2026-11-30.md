# Phase 2 Wave 17 checkpoint — 2026-11-30

## Authority and gate state

V2 Project Catalog v1.0 SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b` controls requirement meaning; D02 rev15.13 is the architecture source; D04 retains its controlling status; adopted Main Execution Plan rev1.1 controls sequence. This checkpoint records source/design evidence only. Stage 1 remains IN_PROGRESS; Stage 2 NOT_STARTED; Step30 and Step35 NOT_STARTED; Step39 NOT_EVALUATED; semantic/runtime acceptance NOT_ACCEPTED; Phase 2 closure NOT_STARTED / NOT_ACCEPTED. Cases are NOT_RUN / NOT_ACCEPTED and contracts NOT_RUNTIME_ACCEPTED.

## Source review

Reviewed the next 20 consecutive D02 reverse units, physical CSV lines 259–278 (Catalog body paragraphs in the one-based DOCX body):

| Source IDs | Catalog paragraph | Disposition | Rationale / evidence
|---|---:|---|
| O26–O28 | 239 | TRACE_ONLY | Four-part distinction begun by already reviewed O25; fragments have no independent criterion. Parent-group atomic representation is unresolved. No dependent records. |
| O29–O30 | 240 | APPLICABLE | Separate detailed 80-domain inventory is maintained and is not replaced by the summary clause. |
| O31 | 241 | NOT_APPLICABLE / HEADING | “B. Technical Scope — Work in a Real Pharmaceutical Environment” is a heading. |
| O32–O33 | 242 | APPLICABLE | Valid, reviewable work output is capability evidence; four capability categories are identified. |
| O34 | 243 | APPLICABLE | Practical/laboratory execution skills are identified as scope; evidence fixtures do not claim physical execution. |
| O35 | 244 | APPLICABLE | Data analysis/modeling skill categories and uncertainty/interpretation are retained. |
| O36 | 245 | APPLICABLE | Programming and reproducible automation workflow capability. |
| O37 | 246 | APPLICABLE | Information/documentation/quality management, preservation, metadata, traceability, access and audit evidence. |
| O38–O39 | 247 | APPLICABLE | Tools are illustrative; toolset is conditional on actual infrastructure, authorized access, intended use and controls. |
| O40–O42 | 248 | TRACE_ONLY | Three capability states are one grouped distinction. They are not syntactic fragments without meaning, but the current source-ID schema requires one exact source text per atom and cannot safely model the parent criterion without a schema/design decision. O43 separately covers the explicit non-claim boundary. |
| O43 | 248 | APPLICABLE | Actual execution must not be claimed absent tools, access, physical capability or evidence. |
| O44–O45 | 249 | APPLICABLE | Programming depth depends on role; computational/data-intensive roles may require substantial programming, while other disciplines may rely on specialist systems/workflows. |

Each applicable source received exactly one atomic obligation, realization contract and measurable design case; all are linked by source ID and stable case ID. Wave17 contracts keep `Primary_Component=NOT_ASSIGNED`, `Acceptance=NOT_RUNTIME_ACCEPTED`; cases are `NOT_RUN` / `NOT_ACCEPTED`. No duty was inferred from generic D02 C06 redesign text. Reverse rows are reverse-only; no same-ID forward duty was inferred.

## Builder and count preservation issue

Builder review showed reviewed non-applicable source units retained generated base contracts and cases. The builder now omits reviewed non-applicable IDs from dependent atoms/cases and retains one-to-one source/atom/case coverage. The first build attempt failed before completion and wrote no complete package. The builder now succeeds with 721 atoms/cases, matching the current reviewed source disposition population.

Historical aggregate count remains unresolved. Wave16 checkpoint reported 725 contracts/cases and cited contract SHA-256 `0746cd7b688c969c8187e2b56e8f655c6ca137eab6d2de9e69e63dd8ebecfb84`, but this exact hash does not match the current files observed at resume or any available snapshot. Wave15 checkpoint reported 721. No pre-Wave15 or pre-Wave17 full snapshot was found. No rows were inserted to force 725. Current generated population is internally linked at 721.

## Validation

- `python -X utf8 tools/phase2_wave17.py`: exit 0 in verification-only/refuse-authoring mode; 20 reviewed; 13 applicable, 6 trace-only, 1 heading; 13 atoms/contracts/cases; next uncovered O46 at physical line 279.
- `python -X utf8 tools/build_phase2_closure.py`: exit 0.
- `python -X utf8 tools/validate_phase2_closure.py`: exit 0, `STRUCTURAL_AND_SOURCE_MECHANISM_PASS`; 865 reverse units, 721 atoms, 333 reviewed source units; Step39 NOT_EVALUATED. This does not establish semantic or runtime acceptance.
- `python -X utf8 -m unittest tools/test_phase2_closure_workflow.py`: exit 0; 16 tests passed.
- `python -X utf8 -m py_compile tools/phase2_wave17.py tools/build_phase2_closure.py tools/validate_phase2_closure.py`: exit 0.
- Direct changed-artifact whitespace scan: 0 trailing-space lines across changed code, CSV and summary. CSV width checks: dispositions 865 rows/18 columns; decision overlay 333/16; contracts 721/23; cases 721/14.

SHA-256 after final build:

| File | SHA-256 |
|---|---|
| `tools/build_phase2_closure.py` | `c8efe116b6bb15eb60a5ec8d999acd8f02baa54a597f711032b945c7c3c86731` |
| `tools/validate_phase2_closure.py` | `dd703cd16698946bd36d2a5d2640bd77fcc353eeafc5b608d8904197b4ddf67a` |
| `tools/phase2_wave17.py` | `8bab2a31e693d430b8f7d1d99a05d1b6e9ac2971c67975745c53f30d437f051a` |
| `evidence/p2_01/P2-28_SOURCE_UNIT_DISPOSITIONS.csv` | `55017e48068115c1d2bdc343b3215c34e4cada31fd23cc4e4e922e0c66eeca88` |
| `evidence/p2_01/P2-28_REVIEWED_DECISION_OVERLAY.csv` | `fca473e784585067dba813e3b865e21eae50eba637d6c00ba9a1ef0038e6db87` |
| `evidence/p2_01/P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv` | `83e70d8c14199e07d25739f95cef82d2abce20a0eb2f3291a65f884848b95fab` |
| `evidence/p2_01/P2-34_DESIGN_VERIFICATION_CASES.csv` | `9eed5289a91a4d47175b78c9835f85f503bfc222ec382c067dd6f6e1510a8709` |
| `evidence/p2_01/P2-PHASE2-CLOSURE-SUMMARY.json` | `202f913cac773283a3a67e365e3c54705d529545ead68fee90cc8cdd2615da32` |

## Remaining issues and next action

1. Resolve the historical full-population discrepancy using an authentic snapshot or explicitly carry it as unresolved; do not force aggregate counts.
2. Decide how parent-level atomic criteria are represented for O25–O28 and O40–O42 while preserving source lineage and exact-text validation.
3. Step30 component decisions and Step35 AT dispositions remain open. Steps36–38 may proceed only where their dependencies/evidence permit. Step39 requires a genuinely independent reviewer.
4. Next uncovered source is L01-S01-C06-O46, physical D02 CSV line 279.
