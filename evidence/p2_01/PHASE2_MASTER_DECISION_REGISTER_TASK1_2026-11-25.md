# Phase 2 Steps 28–39 master decision register — Task 1 checkpoint

## Authority and baseline

This is a derivative engineering checkpoint under Catalog v1.0 (carrier SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`), D02 rev15.13, D04 rev15.13 with ODR-2026-11-07 accepted status, ODR-2026-11-24 technical delegation, and adopted Main Execution Plan rev1.1. It does not amend controlled sources or sequence, A-01…A-17 responsibilities, or V3 boundary. Design evidence is not runtime verification or acceptance.

## Step 28 source-unit method decision

Decision: preserve each D02 reverse-register row and ID as an immutable trace unit; adjudicate its meaning using the Catalog clause text and D02 lineage, status, proposed mechanism, component recommendation, and forward relation. Create derived atomic IDs only when a source unit contains independently testable complete duties; each derived ID must carry parent ID and source span. Do not split lists governed by one predicate.

- Clause headings, identity/context, and rationale remain traceable. Headings and non-normative rationale do not create product duties; identity/principle units may create observable cross-cutting behavior constraints when the Catalog asserts them.
- Obligations require an operational behavior or knowledge contract, within local non-clinical educational scope. A capability statement does not assert implemented capability.
- Restrictions/exceptions constrain their parent duty. Test the permitted and prohibited branches; do not turn the restriction into a new external workflow.
- Exact duplicate/overlap units remain in lineage but do not double-count realization; retain the first stable owner of duplicate realization and report overlap explicitly.
- Reverse-only means only that no same-ID forward mapping exists. It is not evidence of “no obligation.” Do not invent duties from reverse-only evidence; assess the Catalog text and D02 context.
- Explicit product exclusions are out of product coverage but remain in the trace register. Ambiguous scope remains unresolved, not silently in or out.
- Every applicable duty is intended to link to obligation ID, existing A-01…A-17 responsibility, concrete spec section, interface/data/state/error contract as applicable, stable measurable design verification case, evidence type, and acceptance authority. Missing links remain explicit gaps.

## Count reconciliation

Loaded D02 source populations: 865 reverse units, 294 forward units, 595 component assignments, and 418 AT references, of which 243 are weak-screened. Reverse-only units = 865 − 294 = 571; this is a mapping count, not an obligation count. The current builder derives 736 applicable atomic-obligation/case rows from the 865 source units. The remaining 129 = 865 − 736 source units currently generate no atom due to heading, rationale/context, overlap, explicit exclusion, or unresolved/non-applicable disposition under the current rule set. This residual does not establish that each row is semantically non-obligatory; each remains subject to row review. Summary and derivative reports must say 736, never 738, until source-derived generation changes the count. Cases equal atoms by construction and are design-only (`NOT_RUN`, `NOT_ACCEPTED`).

## Adjudicated batch 01 (three clauses; six units)

Catalog v1.0 source locations are the cited `word/document.xml` body paragraphs (1-based); exact clause/source-unit IDs are retained. D02 source rows and component review references are preserved in `P2-28_SOURCE_UNIT_DISPOSITIONS.csv`.

| Clause and units | Disposition and design decision | Status/evidence boundary |
|---|---|---|
| L01-S02-C01-O01/O02, Catalog paragraphs 334–335 | O01 is applicable Professor identity/mission expressed as capability boundaries, not a claim all capabilities exist. O02 qualifies identity: Professor capability is distinct from human, organizational, professional, or legal authority. Candidate components A-03 primary with A-09/A-02 support; no authority workflow. | Row decisions recorded. |
| L01-S02-C02-O01/O02, paragraph 336 | O01 is one compound capability duty (retrieve/analyze, hypothesize, plan/decompose, permitted tools, documented output) bounded by available capability and valid permission. O02 restricts it: theoretical capability grants neither access, execution success, nor permission. Candidate A-03 primary with A-02/A-12/A-09 support. | Row decisions recorded. |
| L01-S02-C03-O01/O02, paragraph 338 | O01 requires distinct observable scientific basis, honest reporting, contextual fit, limitations, and applicable-requirement fields. O02 constrains standards by declared role/environment scope: known mismatch => `NOT_APPLICABLE`; missing scope => `NEEDS_REVIEW`; neither yields compliance/pass. Candidate A-03 primary with A-02/A-12/A-09 support. | Row-specific Step 29 contracts, Step 30 component assignments (15 rows for C01–C03), and measurable Step 34 negative/missing-evidence cases updated; cases remain unexecuted and unaccepted. No formal compliance workflow. |

Six reviewed units; 859 of 865 remain unreviewed. Step 28 remains PARTIAL.

## Adjudicated batch 04 (five-clause range C04–C08; six source units)

Catalog v1.0 body paragraphs 340–345 cover C04–C06; exact source text is at paragraphs 341, 343, and 345. The C04–C08 range contains source units only for C04–C06: reverse rows 456–461 and same-ID forward mappings. The Catalog transitions from C06 paragraph 345 to Section 3 paragraph 346; no C07/C08 text or D02 reverse/forward/component rows exist. No absent rows were invented.

| Source row | Taxonomy / applicability | Decision and dependency |
|---|---|---|
| L01-S02-C04-O01 | identity/principle; applicable | Goal-conditioned teaching, analysis, critique, and coaching remain one compound duty. D02 reverse 456/same-ID forward; A-09 primary, A-02/A-10/A-14/A-15 support. |
| L01-S02-C04-O02 | restriction/exception; applicable | Typed fact/assumption/interpretation/recommendation/decision distinction; Professor output cannot stand for specialist judgment. D02 reverse 457/same-ID forward. |
| L01-S02-C05-O01 | capability/behavior obligation; applicable | Bounded proactive reporting within existing mission/resources; “may” creates no autonomous trigger/intervention. D02 reverse 458; A-10 primary, A-09/A-12/A-14/A-15 support. |
| L01-S02-C05-O02 | restriction/exception; applicable | Mission, access, execution, and change permissions cannot expand; unknown authorization fails closed. D02 reverse 459/same-ID forward. |
| L01-S02-C06-O01 | reporting behavior obligation; applicable | Materiality-filtered task state, assumptions, limits, sources, results, failures, unperformed actions. D02 reverse 460; A-09 primary, A-02/A-10/A-14/A-15 support. |
| L01-S02-C06-O02 | integrity restriction; applicable | Lifecycle states require attributable evidence; fabricated status/evidence cannot mutate state. D02 reverse 461/same-ID forward. |

Six Step 29 atoms link one-to-one to six Step 34 cases; 15 direct Step 30 rows are P2-ALLOC-016–030. D02 REVIEW rows preserve D04 responsibility unchanged. Cases define measurable fields, versions, provenance/fixture hashes, correlation, stable failures, state diff, and evidence artifacts; all remain NOT_RUN/NOT_ACCEPTED. C01–C03 decisions remain in the 12-key overlay. Reviewed total is 12/865; 853 remain unreviewed, so Step 28 is not globally complete.

## Updated dependencies and next batch

Dependent design overlays are keyed by stable IDs in P2-29_REVIEWED_ROW_OVERLAY.csv, P2-30_REVIEWED_ROW_OVERLAY.csv, and P2-34_REVIEWED_ROW_OVERLAY.csv. Batch checkpoint: PHASE2_BATCH_04_CHECKPOINT_2026-11-25.md. Next exact range: L01-S02-C09–C13; inspect all actual source units before adjudication.

## Generator and integrity decisions

The reviewed-decision overlay is authoring data keyed by stable `Source_Unit_ID`; regeneration merges only explicitly marked reviewed fields and retains source lineage from the generated source. Duplicate conflicting reviewed keys fail closed; overlay order is sorted and UTF-8 CSV. Candidate CSVs use Python `csv` with UTF-8 and `newline=''`. Validator checks exact headers, row shape, keys, overlay referential integrity/application, count arithmetic, and status distinctions.

## Dependencies and next batch

Next semantic batch: L01-S02-C09–C13. Inspect source presence and complete Catalog/D02 context before disposition, then reconcile direct Step 29/30/34 dependencies.

Step 39 cannot be accepted by this technical delegate: it requires a distinct competent independent reviewer’s review scope, findings, and signed/attributable receipt. Runtime-design cases also require actual implementation/build/environment execution evidence before any PASS; owner/release acceptance remains separate.

## Task 1 status

Generator preservation/schema/encoding/count mechanics are implemented and focused checks are planned/run in the accompanying task report. No controlled source, plan, or unrelated application files are changed by this checkpoint. Exact Git state and changed-file hashes are recorded in the task report; current pre-existing working-tree changes remain preserved.

## Snapshot hashes and repository state

Branch `main`; HEAD `980bedd4599a7387cf5fb070fa06073191717a1f`; local `origin/main` `c93b8b59361163efc70716250e55dfcaff48f916`; ahead 1, no fetch. Existing unrelated working-tree modifications/deletions were preserved.

- `P2-28_SOURCE_UNIT_DISPOSITIONS.csv`: `ccb9ca8988c16b05c0be204d0963c75a089033be5d256d34208fd977a7c39f5b`
- `P2-28_REVIEWED_DECISION_OVERLAY.csv`: `9e6ab5a5e5d59bdbb7d725338fff3ab919cda3f4d809214d85a54bb01f62e5cf`
- `P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv`: `cb226a3574536741ff323663353e4f7c7fe6559e8b9ba7561a47b8f5ef6ce93c`
- `P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv`: `e3f89e536b5605d7e5df661f3b137acd537ee6a2c717d603d467182cbd3d2ac0`
- `P2-34_DESIGN_VERIFICATION_CASES.csv`: `073ab9066179c8be18fcc8a5fb24c424f8deef14473dae31b805819260da4c3e`
- `P2-35_AT_REFERENCE_DISPOSITIONS.csv`: `fcf3c01719e2d93f9ebcbf66df868be5851a27c35a0961bf87ca68f444169eee`
- `P2-36_INTERFACE_CONTROL_CONTRACTS.csv`: `349615aa86d3897db52a6dae6588896e1779ad095f3a2bcdd9ad20087016c716`
- `P2-PHASE2-CLOSURE-SUMMARY.json`: `6a97fb89968f62782cd9e9a7a82d00b0b304d7e41658da98d26dc6038c4e5a80`
