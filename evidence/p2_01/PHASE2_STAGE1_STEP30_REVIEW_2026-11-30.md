# Phase 2 Stage 1 — Step 30 component assignment review (2026-11-30)

## Authority and method

Requirements: V2 Project Catalog v1.0 (carrier SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`). Architecture: owner-approved D02 rev15.13. D04 rev15.13 remains documentary redesign with owner approval pending; its verification JSON says documentary coverage verified and owner approval status pending. Sequence: adopted Main Execution Plan rev1.1; detailed batch limits/status: `evidence/p2_01/PHASE2_REMAINING_WORK_PLAN_2026-11-28.md`. Product boundary: root `AGENTS.md`. Routine dispositions are delegated only within ODR-2026-11-24, which does not allow source changes, role/identity transfers, or overriding D02 REVIEW.

Compared the 595 source assignments in `P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv` with D02 `Independent_127_Component_Responsibility_Review.csv` (595 rows), the preserved D04 component role/responsibility fields embedded in the source adjudications, Catalog clause IDs/titles and available clause context, D02 recommendation strings/relationship labels, and the linked TS anchor text. No source register or D04 role was edited. The 15 existing overlay rows P2-ALLOC-016..030 were inspected and preserved. They are evidence rows, not acceptance.

## Population disposition

| Population | Rows | Review result |
|---|---:|---|
| D02 supporting match / recommended supporting | 219 | Supported as candidate responsibility mapping; role retained as D04 SUPPORTING. Row semantic/anchor check still needed. |
| D02 MATCH / supporting recommended primary | 75 | Candidate recommendation aligns with D02; D04 supporting responsibility preserved. |
| D02 supporting match / primary recommended supporting | 60 | Candidate realignment to supporting follows D02 recommendation; D04 primary role remains source baseline. |
| D02 MATCH / primary recommended primary | 34 | Candidate primary recommendation aligns with D02; D04 role retained. |
| D02 REVIEW / supporting outside recommended set | 174 | D02 unresolved; retain D04 responsibility, no semantic assignment promotion. |
| D02 REVIEW / primary potential primary review | 33 | D02 unresolved; retain D04 responsibility; requires architecture/owner decision for role change. |

The two REVIEW groups total 207. Among the other 388, 279 are support-confirmation rows and 109 are primary-recommendation rows. These classifications compare recommendations and recorded role labels; they do not establish that each Catalog duty semantically belongs to the linked component. The source population lacks a per-assignment D02 exact spec citation and clause-body rationale adequate for all rows, and bulk-generated overlay text does not supply independent evidence. Thus **0 additional rows qualify for a reviewed overlay** in this pass; no unsupported overlay was fabricated. The existing 15 overlays remain exactly as found and have `Acceptance=NOT_ACCEPTED`; their checks remain pending.

All 595 rows preserve assignment IDs, Catalog IDs, original D04 role/responsibility, and acceptance. No ID duplicates or missing D02 assignment identity observed. Linked anchors are syntactically present as candidate TS sections; their clause-specific adequacy is pending. Required source evidence gap: D04 does not have a row-specific exact location/reference in the P2-30 source rows, and the 127-entry D02 review supplies recommendation text rather than final assignment authority. No ownership transfer is made.

## Status

Step 30 is **PARTIAL / BLOCKED**: 595/595 rows were compared at population/source-field level; 388 recommendations are directionally supported candidates, 207 remain unresolved under D02 REVIEW. Row-specific Catalog semantics and anchor adequacy remain unverified for the population. P2-30 acceptance remains NOT_ACCEPTED throughout. The source files and existing overlay are unchanged.
