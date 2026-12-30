# Part 2A — Authoritative Source Population Baseline

**Project:** Pharmaceutical Expert System V3  
**Baseline date:** 2026-12-04  
**Status:** Source population established for continuation. Part 2 is not complete.

## Authority and method

V2 Project Catalog v1.0 remains the controlling requirements baseline (SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`). D02 rev15.13 is the controlling architecture and technical direction. The controlling D02 package is `docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/`; its QA manifest identifies owner approval and package source counts. Counts below were recomputed from actual CSV records using unique IDs and joins, not adopted from historical summary assertions. The reverse register and disposition register were joined by original source ID; overlay membership identifies previously reviewed rows.

## Current authoritative population

| Measure | Current count | Evidence / interpretation |
|---|---:|---|
| Reverse-source units | 865 | `Independent_174_Reverse_Obligation_Coverage.csv`; 865 unique `Obligation_ID` values |
| Forward-source units | 294 | `Independent_127_Obligation_Ledger.csv`; 294 unique `Obligation_ID` values |
| Reverse-only units | 571 | Current P2-28 register has 571 `REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED`; remaining 294 are same-ID forward |
| Previously reviewed source units | 333 | `P2-28_REVIEWED_DECISION_OVERLAY.csv`; 333 unique source IDs |
| Unreviewed source units | 532 | 865 reverse IDs minus 333 overlay IDs; first in authoritative register order is `L01-S01-C06-O46` |
| Existing applicable obligations | 721 | Current dispositions classify 721 units `APPLICABLE`; 721 matching rows in P2-29 realization contracts and P2-34 design verification cases |
| Trace-only units | 85 | Current disposition scope `TRACE_ONLY` |
| Excluded units | 57 | Disposition `EXPLICIT_EXCLUSION` (within the 59 not-applicable scope rows) |
| Non-applicable units | 59 | Current disposition scope `NOT_APPLICABLE` |
| Missing source references | 0 | All 865 reverse IDs have a disposition; no blank disposition source ID; no missing/orphan reverse IDs in this join |
| Conflicting source references | 0 structural; semantic conflicts remain | Every disposition source ID matches the reverse register and text/reference lineage fields are populated. This does not certify semantic correctness or authorship provenance. |

The 721 applicable and 144 non-applicable (85 trace-only + 59 not-applicable) split accounts for all 865 units. The 57 explicit exclusions are a disposition subtype, not additional to the 59 not-applicable units. The 294 forward IDs are unique, and the current source-disposition register preserves these as same-ID forward relationships; reverse-only status does not infer a forward duty.

## Existing registers, overlays, and work population

- **Authoritative reverse-source register:** `docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/Source_Registers/Independent_174_Reverse_Obligation_Coverage.csv` (865 rows).
- **Forward-source register:** `.../Source_Registers/Independent_127_Obligation_Ledger.csv` (294 rows).
- **Related D02 registers:** `Independent_127_Component_Responsibility_Review.csv` (595 assignment rows) and `Independent_127_AT_Topic_Definition_Crosswalk.csv` (418 topic/reference rows).
- **Source-unit disposition register:** `evidence/p2_01/P2-28_SOURCE_UNIT_DISPOSITIONS.csv` (865 source rows).
- **Reviewed decision overlay:** `evidence/p2_01/P2-28_REVIEWED_DECISION_OVERLAY.csv` (333 unique reviewed rows; scope split 274 applicable, 55 trace-only, 4 not-applicable).
- **Atomic-obligation/design registers:** `P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv` (721 unique atomic IDs) and `P2-34_DESIGN_VERIFICATION_CASES.csv` (721 unique cases). Related P2-01 traceability has 865 rows; P2-02 forward/reverse reconciliation has 865 rows.
- **Further overlays:** P2-29 (268 rows), P2-30 component assignments (15 rows), P2-34 (268 rows), and P2-35 AT-reference overlay (0 rows). Full registers: P2-30 (595 rows), P2-35 (418 rows), P2-36 interface contracts (10 rows). Overlay row counts denote recorded review rows, not accepted completion.
- **Historical review/checkpoint evidence inspected:** `PHASE2_STAGE1_DIAGNOSIS_2026-11-30.md`, `PHASE2_STAGE1_DISCREPANCY_CHECKPOINT_2026-11-30.md`, `PHASE2_WAVE16_CHECKPOINT_2026-11-29.md`, `PHASE2_WAVE17_CHECKPOINT_2026-11-30.md`, `P2-PHASE2-CLOSURE-SUMMARY.json`, and `P2-01_COVERAGE_SUMMARY.json`.

## Historical population reconciliation

The live P2-28 overlay is 333 rows (274 applicable, 55 trace-only, 4 not-applicable). The Wave16 checkpoint and P2-01 coverage/closure summary preserve an earlier population of 313 reviewed (260 applicable, 49 trace-only, 4 not-applicable). The exact 20-row difference in the live overlay is `L01-S01-C06-O26` through `L01-S01-C06-O45` (14 applicable, 6 trace-only, zero not-applicable). These rows also exist in the full disposition register. Historical records are retained unchanged; this report records the live register state without asserting the 20 rows' semantic adequacy or provenance. The 20 additions are not evidence of valid review merely by presence.

An earlier discrepancy checkpoint additionally reported a different historical full contract/case population of 725; current P2-29 and P2-34 each contain 721. The current live disposition's 721 applicable units join the 721 current contracts and cases. No authoritative historical byte snapshot establishing which earlier 725-row variant is canonical was identified here; current counts are anchored to actual current bytes and their SHA-256 values below.

The first unprocessed source unit, using row order in the authoritative reverse register and current overlay membership, is **`L01-S01-C06-O46`**. This is a population boundary only; no authorization or semantic readiness for processing is implied.

## Provenance and current SHA-256

| Artifact | SHA-256 |
|---|---|
| D02 controlling architecture DOCX | `409757a843cc1b48b3adf43136c9ca6c1b813c509adcd02e01f54e98a48e888b` |
| D02 controlling architecture PDF | `2d2e7d804e93ee53d107fbfe4a6a1294269411eab7192f92ca6af238d414ab04` |
| D02 controlling registers XLSX | `908cfb61b5d32dd455bb55ccf46596e65a30a124c69ad76919932277295d45a4` |
| D02 QA/provenance JSON | `83f46d5f5a3cde5733e1b2e6f09a67c31bdef81b82352327317a16ae6102b099` |
| Forward ledger CSV | `9142615f03670d631fc18143efed1b6c88de8206c1ff2da8763c3401aa60ebcd` |
| Reverse coverage CSV | `aa7b65936b8b6528562f42af27c60e8a505ca1b019668e3f5a21c23f80e3edc3` |
| P2-28 dispositions CSV | `55017e48068115c1d2bdc343b3215c34e4cada31fd23cc4e4e922e0c66eeca88` |
| P2-28 reviewed overlay CSV | `fca473e784585067dba813e3b865e21eae50eba637d6c00ba9a1ef0038e6db87` |

The D02 QA manifest independently states 294 forward units, 865 reverse units, 595 component assignments, and 418 AT references, and records the DOCX/XLSX/PDF hashes and approval authority. P2-01 coverage summary records the prior 313 reviewed state and older overlay hashes; its figures are historical relative to the live overlay hash above.

## Evidence boundary

This baseline establishes counts, IDs, register joins, artifact identity, and a historical count discrepancy. It does not establish semantic audit completion, independent provenance for disputed historical rows, runtime capability, scientific validation, acceptance, or Phase 2 completion. Preserve the controlling sources and all historical records; subsequent processing should begin at the identified unprocessed ID only under the governing Phase 2 work instructions and gates.
