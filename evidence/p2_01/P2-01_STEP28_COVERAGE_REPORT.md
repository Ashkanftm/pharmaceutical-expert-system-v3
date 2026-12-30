# P2-01 Step 28 Traceability Foundation — 2026-11-23

## Scope and authority

This is a derived engineering crosswalk for Phase 2 Step 28. It does not replace or alter Catalog v1.0, D02 rev15.13, D04 rev15.13, owner decisions, or the rev1.1 plan. The source-unit IDs and wording are preserved from D02's reverse register; no unit is asserted to be atomic solely because of its identifier suffix or because D02 labels it an obligation. No application code was changed and no software behavior, implementation completion, verification, or owner acceptance is claimed.

## Register relationships

P2-01_ATOMIC_OBLIGATION_TO_DESIGN_TRACEABILITY.csv is a derived 865-row join of Independent_174_Reverse_Obligation_Coverage.csv, catalog_to_professor_conformance_matrix.csv, component_allocation_reconciliation.csv, and TECHNICAL_SPECIFICATION_REGISTER.csv. It preserves exact source unit IDs/text and reverse status; links to a forward unit only on exact matching ID; carries the current allocation unchanged; displays component specifications only as candidates; and explicitly marks missing obligation-level specification, realization-target, and stable verification-case links. The filename retains the requested task naming, but the Obligation_Granularity_Status column explicitly states that source-unit atomicity was not independently assessed.

P2-01_TRACEABILITY_EXCEPTION_REGISTER.csv retains unresolved scope, explicit exclusions, weak/narrative verification cases, the 93 Step 30 primary-allocation flags, and every weak AT row without using AT IDs as requirements. Statuses do not imply a Step 30 adjudication or Step 35 disposition.

## Granularity

- 865 unique D02 reverse source units across 174 canonical Catalog clauses were carried forward.
- The 294-unit forward ledger is linked by exact ID for all 294 rows. The remaining 571 reverse units have no matching forward-ledger unit ID; this is a register-structure difference, not a fabricated mismatch repair.
- Granularity assessment completed: 0. No independent atomization review was performed; therefore 0 units are declared sufficient, 0 derived atomic IDs were created, and all 865 remain SOURCE_UNIT_UNASSESSED. This avoids claiming semantic atomicity without review.
- 90 reverse source-unit texts contain a semicolon or dash-like separator heuristic; this is only a review aid and is not treated as proof of compoundness. Clause-level row multiplicity is recorded in the crosswalk through stable parent IDs.

## Scope and coverage

The existing 174-clause engineering disposition contains 117 APPLICABLE_PROFESSOR_BEHAVIOR, 10 APPLICABLE_TECHNICAL_ENABLER, 41 CONTEXTUAL_NON_SOFTWARE, and 6 UNRESOLVED clauses. This source does not use the requested scope vocabulary verbatim; the crosswalk maps its existing applicable behavior/enabler values to IN_SCOPE, contextual non-software to OUT_OF_SCOPE, and unresolved to NEEDS_SCOPE_REVIEW, retaining the source value. The D02 reverse register additionally marks 53 of its source units as explicit product-scope exclusions; these are recorded separately and excluded from product coverage.

Coverage across 865 reverse units:

- Scope: 288 IN_SCOPE, 564 OUT_OF_SCOPE (including 53 explicit unit exclusions), 13 NEEDS_SCOPE_REVIEW. The 13 rows belong to six unresolved Catalog clauses; do not interpret this as 13 new unresolved clauses.
- Existing current component assignments are present on 294 reverse rows by parent-clause join. This clause-level association is inherited from the 595-row register and is not a per-source-unit adjudication.
- Exact obligation-level specification links: 0. Candidate component-spec references are shown but are not promoted to verified mappings.
- Obligation-level intended implementation targets: 0.
- Stable design verification-case IDs: 0. D02's verification prose is preserved separately.
- Weak AT references used as requirement evidence: 0. All 243 weak records are preserved in the exception register for Step 35.
- D02 reverse source units not linked to a forward-ledger unit ID: 571; these retain their reverse source ID and are not treated as missing requirements absent an authoritative one-to-one expectation.
- Exception register rows: 554 (6 unresolved scope clauses, 53 exclusions, 159 weak/narrative verification flags, 93 Step 30 allocation flags, 243 weak AT records).

## Bidirectional and orphan findings

Forward trace is established from Catalog clause to D02 reverse source unit and parent Catalog ID. An exact-ID link to the 294 forward ledger units exists for 294 reverse rows. Reverse trace is therefore structurally available by parent ID, but full semantic bidirectional coverage is NOT ESTABLISHED. The D02 reverse register itself includes mechanism, component recommendations, state/control narrative, verification narrative, and disposition fields; these are design candidates and do not meet this task's exact contract/case link requirement.

No orphan implementation target or verification case is asserted: no stable obligation-level implementation-target or design-case IDs were available for this crosswalk. The technical specification register lists 25 specs; direct component mapping produces candidate specifications, not clause-specific or source-unit-specific contracts. Orphan-ness of those specifications against all obligations has not been independently determined. Component primary/supporting conflicts remain assigned to Step 30.

The current Catalog engineering matrix has six UNRESOLVED clauses: L02-S06-C02, L02-S06-C03, L02-S06-C04, L02-S06-C06, L02-S06-C07, and L03-S10-C05. No scope was inferred for them.

## Validation

In-memory validation was performed with PowerShell import/join and read-only checks. It confirmed 865 unique reverse IDs, 174 unique canonical Catalog IDs, 294 unique forward IDs, 595 unique allocation rows, 418 AT rows, 25 specification entries, and exact ID matching for 294 forward/reverse units. Component references were checked against the preserved assignment register; specification candidates were looked up in the specification register. No stable verification-case registry exists in the inspected inputs, so no such references were generated. The existing tools/validate_v3_working_baseline.py was NOT RUN because inspection showed it writes evidence/subplan_a/v3_working_baseline/validation_summary.json; running it would alter a pre-existing working-tree path outside the task deliverable. No formatter, generator or software test was run.

## Status recommendation

- P2-01 documentation work: PARTIAL — a reversible, source-preserving joined crosswalk and explicit exception register are available for review; granularity and obligation-level design links remain unestablished.
- Step 28: PARTIAL.
- Criterion 1 closure: OPEN / NOT ACCEPTED. Applicable obligations lack supported obligation-level contract/realization/verification paths and atomicity has not been established. No criterion closure is claimed.

## Next bounded task

Perform a source-grounded granularity assessment of the 865 D02 reverse units against Catalog v1.0 text and qualifications, beginning with high-multiplicity clauses, and record only justified derived atomic IDs with parent links. Then map reviewed units to exact technical-specification sections and stable design verification case identifiers. Keep unresolved scope and Step 30 allocations separate.
