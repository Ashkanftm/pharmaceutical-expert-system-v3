# Phase 2 Stage 1 discrepancy checkpoint — 2026-11-30

## Authority, scope, and gate

This checkpoint records Phase 2 Stage 1 only. It excludes Phase 0 and Stage 2 and does not claim Phase 2 closure. Requirements are controlled by Catalog v1.0 (SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`); architecture/technical direction by D02 rev15.13; D04 remains documentary redesign verified with owner approval pending, notwithstanding its separate verification JSON's documentary coverage status; sequence by adopted Main Execution Plan rev1.1 (SHA-256 `ea008873ae2c142068852a6a3b3bc1a0de15d90286836b840f3c3e5e8929d93e`). The active owner delegation dated 2026-11-24 permits bounded Phase 2 design/register decisions but does not permit changing controlling sources or claiming acceptance.

The exact Stage 1 population is governed by the adopted plan and the remaining-work plan: Step 28 dispositions for 865 reverse units; Step 29 realization contracts for applicable units; Step 30 adjudications for 595 component assignments; Step 34 measurable design cases for applicable atoms; Step 35 dispositions for 418 AT references; Steps 36–38 interface, model, security and technical-decision design; then Step 39 independent review and receipt after authorship freezes. Exit requires the plan's seven design criteria to each be evidenced CLOSED or explicitly BLOCKED with residual and dependent implementation excluded, and the applicable independent review/receipt required by Step 39. This checkpoint does not satisfy that gate.

## Independently computed live register state

All figures below were derived from exact CSV rows at this checkpoint, not from the closure summary.

| Register | Live rows | Reviewed rows | Notes |
|---|---:|---:|---|
| D02 reverse units / P2-28 dispositions | 865 / 865 | 333 | 333 unique reviewed full IDs; dispositions cover every reverse ID exactly, no missing/orphan IDs |
| Reviewed P2-28 scope | — | 274 applicable, 55 trace-only, 4 not applicable | Sum = 333 |
| P2-29 contracts | 721 | 268 overlay rows | Current contract full IDs are unique and agree with all 721 full-disposition applicable IDs |
| P2-34 cases | 721 | 268 overlay rows | Current case IDs are unique and agree with contracts; exact source-to-case linkage validated for reviewed applicable rows |
| Step 30 component assignment rows | 595 | Overlay status requires per-row status filter | 595 full rows; current adjudication field values are not equivalent to reviewed row decisions |
| Step 35 AT reference rows | 418 | Overlay status requires per-row status filter | 418 full rows; AT references remain topics, not requirements |
| Step 36 interface contracts | 10 | — | Candidate design only; each current runtime status is not verified by design |

### The 333 versus 313 conflict

The current P2-28 reviewed overlay has 333 unique rows with scope split 274/55/4. The Wave16 checkpoint and closure summary report 313 reviewed with split 260/49/4. The exact discrepancy is 20 source IDs; joining live overlay rows absent from that checkpoint category split yields 14 applicable and 6 trace-only, with no NOT_APPLICABLE delta. These are the C06 O26–O45 rows. They are present in current overlay and source dispositions; the current full registers have 721 contracts and cases and do not add dependent rows for trace-only sources.

This proves the checkpoint/summary split is stale relative to current live bytes; it does not establish the provenance or semantic validity of the 20 decisions. Wave16 records a different full population (725) and different file hashes than the current files/Wave17 checkpoint (721). No authoritative pre-wave snapshot establishes which historical write produced each variant. The closure summary is therefore left unchanged. No controlling source register or existing reviewed decision was edited.

The current disposition full-register scopes are 721 applicable, 85 trace-only and 59 not applicable (865 total). The overlay contains only 333 reviewed IDs, so the remaining 532 are not reviewed decisions. Contracts/cases are 721 each; exact linkage checks found no duplicate contract source IDs, no missing reviewed-applicable contract/case, and no dependent record for a reviewed non-applicable source. These structural joins do not validate semantic adequacy.

The first uncovered reverse unit, recomputed by joining D02 reverse order to reviewed decision IDs, is `L01-S01-C06-O46` at one-based data position 279 (physical CSV line 280 including header). The earlier Wave17 label 279 corresponds to data-position convention, not physical line. There is no C06 O26 uncovered row. `L01-S01-C01-O26` and `L01-S01-C06-O26` remain distinct full IDs.

## O29–O45 reconciliation and provenance

The companion CSV `O29_O45_RECONCILIATION_2026-11-30.csv` contains one row per exact source ID, Catalog paragraph, exact excerpt, D02 reverse position/text, forward match, clause-level component/AT row counts, current disposition and overlay state, contract/case existence, current oracle text, provenance and disposition status. Every row records that the source is reverse-only; no same-ID forward unit exists and no forward duty was inferred. C06 has zero clause-level component and AT rows; no assignment was inferred. Existing exact rows and dependent records were preserved.

Catalog paragraphs 239–249 (body paragraph numbers, one-based) are the exact cited locations. Paragraph 240 states: “The detailed inventory of 80 specialty domains and their associated technical skills, example tools, and expected outputs is maintained as a separate reference artifact. It is not replaced by this summary clause.” Current O29/O30 have generic source-text echo oracles, not inventory identity/version/approval/count/content/hash assertions. They are classified BLOCKED pending an authoritative inventory and source-specific criterion.

O31 text is the paragraph 241 heading “B. Technical Scope — Work in a Real Pharmaceutical Environment”. The current row is APPLICABLE/OBLIGATION and has dependent contract/case; this conflicts with its heading semantics. It is classified UNSUPPORTED, but not altered because its exact-row provenance cannot be established from tracked history or controlling source records.

O32–O45 are currently classified as provenance-unverified: record existence and exact source linkage are observable, but their current `Expected_Observable_Result` is generic source-text echo (“evaluate source text …; return structured outcome…”) and does not specify a measurable expected result against each substantive Catalog duty. Existing case/contract rows are preserved. Each row's reason appears in the companion CSV.

For O29–O45, “record exists” means an exact current source/overlay/contract/case row can be joined; “record supported” requires the Catalog text and a measurable criterion that covers its meaning; “provenance verified” requires traceable authorship/change evidence. The latter two are not established for current O29–O45 rows.

## 80-specialty inventory search

Searched project root with `rg --files`, the V2 owner package contents, all files under `Document` including `Document/V.2`, controlled sources, and archive ZIP entry manifests for the owner-approved package, corrected-review package, and archived owner-approved packages. ZIPs were read by enumerating member names and hashing each archive; no archive contained a specialty/domain/skills inventory member. Existing extracted owner package `release` contains 16 listed documents/registers, including Catalog and source inventory manifests, but no separately identified authoritative 80-domain inventory. `Document/V.2` search found specialist review requests and general source inventories only.

No candidate with verifiable identity, version, owner approval, content count 80, and cited-package hash was found. The owner package ZIP searched has SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; corrected-review ZIP SHA-256 `cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46`; archived owner-approved variants were also inspected. Search was limited to files available under this repository and mounted `Document` roots; no external/missing drive was assumed accessible. O29/O30 criteria depending on the inventory remain blocked.

## Wave runners and source continuation

Wave16 and Wave17 runners now compute their batch from the live reverse register and reviewed full-ID set, derive positions dynamically, validate duplicate IDs, exact source/contract/case joins, and verify that non-applicable reviewed sources have no derived record. `--verify-only` and `--dry-run` never write. `--author` lists missing source-specific criteria and exits before any write when its map is incomplete. Neither runner contains a hard-coded wave membership, next source ID or row. Existing reviewed rows do not act as an authorization to rewrite them.

No new source rows were processed: current O26–O45 rows have unverified provenance and inadequate/missing source-specific oracles; the inventory blocker also affects O29/O30. Remaining source work must continue only after those criteria/provenance blockers are resolved; independent eligible Step 30/35–38 work is assessed separately and has not been silently closed here.

## Step 30 and Steps 35–38 gate snapshot

The 595 assignment rows, 418 AT-reference rows, and 10 interface contracts exist. Existence does not establish completion. The full row schemas include decision/work/check/acceptance fields; current reviewed-overlay counts alone are insufficient because overlays can be subsets and do not prove evidence quality. Step 30 assignments carry `VALIDATOR_PENDING` on the sampled rows; Step 35 full records contain a mixture of carried-forward and Phase 2 disposition fields and are not accepted merely by count. Step 36 interface rows explicitly state runtime status `NOT_VERIFIED_BY_PHASE2_DESIGN`. No complete independent semantic audit of these populations against all Catalog/D02/D04 obligations is evidenced. Steps 37–38 therefore remain open pending exact model/security/technical-decision evidence; eligible work beyond this bounded reconciliation was not fabricated. Step 39 remains independent and NOT_EVALUATED.

## Wave16 preservation evidence

SHA-256 before this task's edits, computed directly from workspace bytes:

| Wave16-owned artifact | SHA-256 |
|---|---|
| `tools/phase2_wave16.py` | `da0f3d272fa329e2bfdf8fc7e0d71087c1` |
| `evidence/p2_01/PHASE2_WAVE16_CHECKPOINT_2026-11-29.md` | `a83abbc38855dc1b4518745f8c419216468ee1325e97c4373ae30fa5d05d8344` |
| `evidence/p2_01/P2-28_SOURCE_UNIT_DISPOSITIONS.csv` | `55017e48068115c1d2bdc343b3215c34e4cada31fd23cc4e4e922e0c66eeca88` |
| `evidence/p2_01/P2-28_REVIEWED_DECISION_OVERLAY.csv` | `fca473e784585067dba813e3b865e21eae50eba637d6c00ba9a1ef0038e6db87` |
| `evidence/p2_01/P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv` | `83e70d8c14199e07d25739f95cef82d2abce20a0eb2f3291a65f884848b95fab` |
| `evidence/p2_01/P2-34_DESIGN_VERIFICATION_CASES.csv` | `9eed5289a91a4d47175b78c9835f85f503bfc222ec382c067dd6f6e1510a8709` |

The Wave16 runner itself was changed only to repair its stale guard. The checkpoint and registers above were not edited. Post-edit hashes and validation evidence are recorded in the task report.

## Status

Phase 2 Stage 1: **PARTIAL/BLOCKED**. Structural register joins are partially verified for current bytes. O29/O30 are blocked by missing authoritative inventory; O31 is unsupported and provenance-unverified; O32–O45 are provenance-unverified with non-measurable current oracle text. Counts and historical row provenance conflict across checkpoints. Steps 30 and 35–38 remain open; Step 39 is NOT_EVALUATED and must be performed by an independent reviewer. No runtime implementation, semantic acceptance, owner acceptance, or Phase 2 overall closure is claimed.
