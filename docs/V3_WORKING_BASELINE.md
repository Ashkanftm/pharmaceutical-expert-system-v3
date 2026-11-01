# V.3 working baseline — 2026-10-27

**Status:** Practical engineering baseline for a solo educational/presentation project. Historical V.2 formal gate records remain historical. This record sets the current V.3 working direction; it does not assert regulatory approval, source-document approval, or completed implementation.

## Controlling owner direction

The active **Pharmaceutical Expert System scope boundary (2026-11-01)** in [`docs/DECISIONS.md`](DECISIONS.md) limits the system to scientific and technical operations. Governance, legal/regulatory, licensing/copyright/permitted-use, ownership/authority/delegation/approval/authorization, institutional-policy, and administrative matters are handled by the owner externally and must not be system workflows, fields, checks, gates, triggers, or decisions. This does not negate external obligations. Ordinary technical integrity/security safeguards and scientific reproducibility, provenance, validation, and quality controls remain in scope; do not add license-related metadata or checks.

The owner's 2026-10-31 project authority delegation is recorded in `docs/DECISIONS.md` under **V3 owner project authority delegation (2026-10-31)**. Ownership remains with the owner; the record distinguishes project access and modification, process execution, and authority to change protected components and governance rules.

Owner instructions and exact-scope owner decisions are mandatory within their scope. Apply explicit supersession only to the scope stated; preserve prior evidence and record unresolved conflicts without inferring approval or authority. The consolidated source/authority interpretation is in `docs/DECISIONS.md`. The selected 584 archive controls the bounded PA-00A V.2 archive selection; the distinct 090 archive remains the exact sidecar-approved package. Approval applicability to differing 584 package members remains unresolved. V.2 gate history does not authorize V.3 work, and Subplan A remains HOLD / NOT PASSED.

## Scope and source use


V.3 is a greenfield implementation. The controlling Catalog requirements identity is **V2 Project Catalog v0.9 (owner-approved; adopted for V3 on 2026-11-01)**, as recorded in `docs/DECISIONS.md`. Its available carrier is labeled v1.0 content-identical reissue; the source inventory identifies that physical file and hash. The original v0.9 bytes were not located and equivalence is not independently verified. Apply clauses where IDs/content demonstrably match the carrier, preserve exact references, and surface discrepancies. Adoption controls requirements interpretation and traceability; it does not authorize an implementation operation or alter V3 scope. Other V.2 documents remain historical design inputs unless separately adopted. Available D02 rev15.7, D04 v1.1, D07/D08 v1.1, and Roadmap v1.7 are byte-identified in `evidence/subplan_a/source_inventory.csv`. Missing claimed later revisions and the named plan v2.1 do not define this working software baseline. The 2026-10-27 owner disposition selects archive 584 for V.2 documentation only.

The assessment workflow is for local, non-clinical educational use. It must not present clinical claims, drug recommendations, or consequential pharmaceutical outputs as validated or suitable for real-world clinical use without appropriate evidence and validation. Use synthetic data for project demonstrations; data acquisition/licensing/permitted-use determinations are external owner responsibilities and are not system functions. Do not use identifiable patient data. Do not expose local endpoints or external actions by default. A future change in intended use, data sensitivity, network exposure, or technical security boundary requires a separate engineering decision before implementation.

## Current architecture

The existing Python domain and application layers preserve evidence, provenance, claim links, uncertainty, and conflicts. An in-memory repository is temporary. The API adapter accepts JSON-compatible payloads but is transport-neutral; the React frontend is a disconnected status shell. These facts describe present code, not accepted clinical capability.

For V.3, keep domain rules independent of transport and storage. The first package should make one bounded evidence-linked assessment flow usable locally. It may add durable local storage and a local API/UI boundary only with explicit schema validation, data limits, and tests. Avoid general autonomous agents, broad pharmaceutical lifecycle execution, external integrations, and model-generated clinical conclusions in this package.

## Working traceability

- `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv` retains 174 historical IDs and corrects four working text spans. These IDs are source references, not automatic V.3 obligations.
- `d02_topics_v3_working.csv` retains 25 historical topics and assigns package scope; `d02_open_items_v3_working.csv` records five V.3 dispositions.
- `d04_components_v3_working.csv` retains 17 components and proposes selective invariant links based on responsibilities; these are V.3 engineering interpretations, not source-approved allocations.
- `requirements_architecture_v3_working.csv` defines six requirements and testable criteria for the first package. Proposed tests are distinguished from existing evidence.

## Material open boundaries

GAP-07's external dataset disposition remains the owner's responsibility and is not a system workflow or gate. Technical identity/provenance needed for reproducibility, data integrity, scientific quality, and validation remain system concerns; the system must not collect or decide rights, permitted use, licensing, or compliance. Existing in-memory state is not durable. The local API has no HTTP serving or authentication boundary; the frontend has no backend connection. Clinical/scientific validity is unverified. A committed Git baseline does not yet exist; the recoverable pre-edit snapshot is `evidence/subplan_a/v3_baseline_snapshot_20261027T1430`.

## Readiness status

Subplan A source-coverage and gate exit remain **HOLD / NOT PASSED**. Structural validation of the inventories is not source or gate closure. The exact source mismatches, missing requested revisions/plan, open D02 items, and governance statuses are recorded in `docs/V3_READINESS.md` and the linked evidence package. This working baseline may inform planning, but does not authorize implementation or reclassify PA-00C/PA-00D/PA-01, WP-00, S0-G0, or G0.
