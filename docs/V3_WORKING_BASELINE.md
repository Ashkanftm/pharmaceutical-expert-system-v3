# V.3 working baseline — 2026-10-27

**Status:** Practical engineering baseline for a solo educational/presentation project. Historical V.2 formal gate records remain historical. This record sets the current V.3 working direction; it does not assert regulatory approval, source-document approval, or completed implementation.

## Controlling owner direction

The owner's 2026-10-31 project authority delegation is recorded in `docs/DECISIONS.md` under **V3 owner project authority delegation (2026-10-31)**. Ownership remains with the owner; the record distinguishes project access and modification, process execution, and authority to change protected components and governance rules.

Owner instructions and exact-scope owner decisions are mandatory within their scope. Apply explicit supersession only to the scope stated; preserve prior evidence and record unresolved conflicts without inferring approval or authority. The consolidated source/authority interpretation is in `docs/DECISIONS.md`. The selected 584 archive controls the bounded PA-00A V.2 archive selection; the distinct 090 archive remains the exact sidecar-approved package. Approval applicability to differing 584 package members remains unresolved. V.2 gate history does not authorize V.3 work, and Subplan A remains HOLD / NOT PASSED.

## Scope and source use

V.3 is a greenfield implementation. V.2 documents are historical design inputs unless a V.3 engineering decision adopts a specific requirement or design element. The available D02 rev15.7, D03 v1.0 content reissue, D04 v1.1, D07/D08 v1.1, and Roadmap v1.7 are byte-identified in `evidence/subplan_a/source_inventory.csv`. Missing claimed later revisions and the named plan v2.1 do not define this working software baseline. The 2026-10-27 owner disposition selects archive 584 for V.2 documentation only.

The assessment workflow is for local, non-clinical educational use. It must not present clinical claims, drug recommendations, or consequential pharmaceutical outputs as validated or suitable for real-world clinical use without appropriate evidence and validation. Use synthetic or rights-cleared data; do not use identifiable patient data. Do not expose local endpoints or external actions by default. A future change in intended use, data sensitivity, network exposure, or security boundary requires a separate decision before implementation.

## Current architecture

The existing Python domain and application layers preserve evidence, provenance, claim links, uncertainty, and conflicts. An in-memory repository is temporary. The API adapter accepts JSON-compatible payloads but is transport-neutral; the React frontend is a disconnected status shell. These facts describe present code, not accepted clinical capability.

For V.3, keep domain rules independent of transport and storage. The first package should make one bounded evidence-linked assessment flow usable locally. It may add durable local storage and a local API/UI boundary only with explicit schema validation, data limits, and tests. Avoid general autonomous agents, broad pharmaceutical lifecycle execution, external integrations, and model-generated clinical conclusions in this package.

## Working traceability

- `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv` retains 174 historical IDs and corrects four working text spans. These IDs are source references, not automatic V.3 obligations.
- `d02_topics_v3_working.csv` retains 25 historical topics and assigns package scope; `d02_open_items_v3_working.csv` records five V.3 dispositions.
- `d04_components_v3_working.csv` retains 17 components and proposes selective invariant links based on responsibilities; these are V.3 engineering interpretations, not source-approved allocations.
- `requirements_architecture_v3_working.csv` defines six requirements and testable criteria for the first package. Proposed tests are distinguished from existing evidence.

## Material open boundaries

GAP-07 remains open for any real dataset use: identity, provenance, rights, permitted purpose, classification, access, retention, and representativeness require review. Existing in-memory state is not durable. The local API has no HTTP serving or authentication boundary; the frontend has no backend connection. Clinical/scientific validity and regulatory suitability are unverified. A committed Git baseline does not yet exist; the recoverable pre-edit snapshot is `evidence/subplan_a/v3_baseline_snapshot_20261027T1430`.

## Readiness status

Subplan A source-coverage and gate exit remain **HOLD / NOT PASSED**. Structural validation of the inventories is not source or gate closure. The exact source mismatches, missing requested revisions/plan, open D02 items, and governance statuses are recorded in `docs/V3_READINESS.md` and the linked evidence package. This working baseline may inform planning, but does not authorize implementation or reclassify PA-00C/PA-00D/PA-01, WP-00, S0-G0, or G0.
