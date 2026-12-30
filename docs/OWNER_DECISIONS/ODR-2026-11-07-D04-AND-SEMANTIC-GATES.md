# Owner decision request: semantic closure and D04 status

**Record ID:** ODR-2026-11-07-D04-AND-SEMANTIC-GATES  
**Status:** SUPERSEDED BY OWNER CONFIRMATION
**Created:** 2026-11-07

## Authority and evidence reviewed

- The owner-adopted execution authority is `docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx`; it makes Phases 0â€“2 mandatory gates and bars dependent implementation while semantic/design gates are open.
- D02 rev15.13 is the controlling technical-direction source. Its Â§3 lists seven design-acceptance criteria and explicitly marks the set NOT CLOSED. The D02 QA JSON repeats that status and says full atomization is not certified.
- D04 rev15.13 Markdown states â€œVerified documentary redesign; owner approval pending.â€ Its JSON verifies documentary coverage while stating `owner_approval_status: PENDING_OWNER_APPROVAL`. This is not approval evidence. No separate attributable approval record was located in the reviewed active project records.
- The November 6 candidate crosswalk set is review material, not an accepted disposition: 294 forward rows unresolved, 865 reverse rows unresolved, 174 clause rows unresolved, 595 component rows preserve the current registry and leave candidate allocations unresolved, and 243 weak AT rows remain to be removed or justified.
- Existing authority records bind V2 Project Catalog v1.0 / D03 as the sole V3 requirements baseline. Do not substitute v0.9 source bytes or claim source equivalence.

## Decisions required

1. **D04 approval:** approve or reject the exact D04 rev15.13 redesign artifact and define approval scope, or confirm that it remains documentary input pending further review. Approval must not be inferred from its coverage verification.
2. **Semantic acceptance authority:** identify the qualified reviewer/authority and review method for clause/source-unit semantic adjudication, including non-English source text, or direct a specific review arrangement.
3. **Disposition authority for design proposals:** confirm who may accept/reject proposed D02 realization mechanisms, component allocation changes, and six L01-S01 corrections, preserving D04â€™s actual status and the V3 boundary.
4. **Acceptance thresholds:** authorize measurable design-level acceptance thresholds where the controlling sources do not establish them, or direct the reviewer to propose thresholds for a later decision. No thresholds have been silently invented.

## Affected work and safe progression

Blocked: completion of D02 criteria 1â€“7; semantic acceptance of the 174 clauses, 294 forward units and 865 reverse units; 595 row-level contract allocations; final disposition of 243 weak AT links; acceptance of six foundational L01-S01 designs; approval of complete implementation-ready specifications and dependent build work packages. Details are in `docs/ENGINEERING_READINESS_REGISTER_2026-11-07_HISTORICAL_SNAPSHOT.csv`.

Can proceed independently: preserve source baselines; maintain repository and authority records; develop validation tooling that checks identifiers/counts/links without deciding semantics; document the present project boundary; maintain already accepted WP-3.1/WP-3.2 evidence within their bounded scope. These activities do not pass Phases 0â€“2 or authorize dependent implementation.

## Requested response format

For each numbered decision: decision, exact artifact/scope, responsible review/acceptance authority, any conditions, and effective date. If an item remains pending, state that explicitly so dependent work stays blocked.

## Superseding owner instruction (2026-11-07)

The owner explicitly confirmed D02 rev15.13 and D04 are accepted and approved, and accepted existing semantic traceability depth as sufficient. The prior decision requests are superseded. Preserve source artifacts and their historical contents. The active workstream is technical specification completeness; no implementation is authorized.