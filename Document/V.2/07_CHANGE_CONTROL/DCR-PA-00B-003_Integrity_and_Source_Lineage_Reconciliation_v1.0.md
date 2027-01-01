# Document Change Record — PA-00B Integrity and Source-Lineage Reconciliation

Record ID: DCR-PA-00B-003  
Version: 1.0  
Date: 2026-10-25  
Type: Controlled documentary integrity audit and source-lineage continuation  
Status: EXECUTED / PARTIAL; MANIFEST DISCREPANCIES OPEN; MATRIX NOT ISSUED  
Authority: User instruction PA-00B Part 2; documentary changes and integrity reconciliation only  
Predecessor: DCR-PA-00B-002; prior mutable evidence snapshots preserved in `08_ARCHIVE/pre_PA-00B_part2_2026-10-25/`  

## Scope and governing controls

Reopened PA-FU reports and records, release manifest v1.13, workspace artifact manifest v2.5, PA-00A closure/authority/ledger records, PA-00B Part 1 handoff and readiness baseline, source baseline manifest, Catalog v1.0 decision, latest task report, and DOC-07/documentary change-control requirements. No application feature or supplied archive was modified. Roadmap, GDODR, owner source documents, package archives, and protected governance controls were not edited.

## Manifest verification findings

Recomputed every populated unique path in release manifest v1.13 and workspace artifact manifest v2.5 using current filesystem existence, byte length, and SHA-256. Blank self rows excluded. Results: release v1.13 has 145 populated rows, 144 unique paths, zero missing paths, one unique-path size/hash mismatch, and one duplicate path (`README.md`); workspace v2.5 has 231 populated rows, zero missing paths, four size/hash mismatches, and zero duplicate paths. The release mismatch is `reports/latest_task_report.md`. Workspace mismatches are `README.md`, `00_GOVERNANCE/PA-00A_authority_version_register.csv`, `06_REPORTS/PA-00A_execution_ledger.md`, and `reports/latest_task_report.md`. The Part 1 reported 1 and 4 mismatch counts are confirmed; it omitted the release manifest duplicate. No expected value was refreshed and neither manifest was changed.

Current actual identities at audit time: README.md 2,524 bytes / SHA-256 `0952448c3f735de59907542c59d4ebbedb97cea03c3250eee0fc0c930c05fcdb`; authority register 42,901 / `dbd2cd3aff4237ca84818c6204b5145b838c4d09610e030038f9ccbf8193cd02`; execution ledger 52,885 / `198445004d37a558659ae05b48842ed6ceadccedfa5a796e64d66dc472758241`; latest report at task start 5,934 / `3e3f3357c75e81cb14111555298135e58a2b7ddab49432cd346b54c9657a3d16`. Full prior expected values remain in the preserved manifest snapshots.

The PA-00A authority register and execution ledger contain later PA-00B Part 1 material than their manifest values; README and task report likewise evolved. Existing preserved history and current bytes support legitimate post-manifest edits rather than proving the current files should be rolled back. However, no complete attributable change chain for every affected byte/version was established in this bounded audit. The records are therefore preserved; authority to replace historic expected hashes with current values has not been established. `README.md` is also listed twice in release manifest v1.13, violating the one-entry-per-required-artifact control. No stale path or missing file was found. These records remain an integrity hold; no full-integrity claim is made.

Before any future manifest repair, preserve the then-current affected files and both manifests; resolve each expected/current version using its change history and authority register; issue the required controlled DCR with source/target identities and approval; issue successor release and workspace manifests with one intended row per artifact; recompute all populated rows, cross-references, and blank self-row convention. Do not repair the protected released manifests in place.

## Source archive identity and member lineage

Direct SHA-256 and size verification found two supplied source archive copies: `01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW.zip` and `01_SOURCE_BASELINE/source_packages/Master_Project_Documentation_Package_v2.2_CORRECTED_REVIEW (1).zip`; each is 507,602 bytes and SHA-256 `cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46`. Both ZIPs contain 21 entries and all entries were opened/read without error. The sidecar and verification JSON were rehashed: 825 bytes / `c3a639d0b08bdece90361485e022abf81a836cb77e6381998270a23e62c9fa4c`, and 566 bytes / `edf8c7726b5a1f2ada369817cbdae26667fc3242761f239cc6610462994f0864`.

The PA-00A receipt and closure record bind `cb639…` as source input to derivative `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72` (509,997 bytes). PA-00A D-01 selects 584 only for its bounded derivative-selection scope. The distinct `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8` archive is 508,950 bytes and is the exact archive bound by the approval sidecar/verification JSON. Both derivatives have 22 readable members. Names and package-control files differ; no inference of identity or sidecar transfer is allowed. A prior record reports 17 divergent members after a particular normalization; this pass did not complete a full member-by-member normalized inventory of both derivatives, so that count is not independently reconfirmed here.

The owner’s explicit disposition in this task—“Owner approval: Confirmed for the complete supplied v2.2 archive. Documents 06–09: Owner-approved, not pending approval.”—is retained as an owner decision applying to the supplied `cb639…` source archive. Report v0.2 records that hash and the reported clause count, but contains stale contradictory text; it is evidence, not the approval authority. The sidecar remains bound only to `090…`. The owner decision resolves approval for clause analysis of `cb639…`; it does not approve a derivative’s distinct package-control bytes. The source-level disposition must be propagated in a successor authority/lineage record under review; current formal registers still reflect the earlier open applicability.

## Traceability and readiness decision

Catalog v1.0 is the owner-selected active Catalog reference under DCR-PA-FU-011. Report v0.2 states 174 clauses (89 L01, 44 L02, 41 L03), but this task did not extract and validate all stable IDs and exact wording against the owner-approved `cb639…` archive. The current PA-00B source baseline manifest binds the supplied folder and archive identities, but does not constitute a verified clause inventory. Therefore no full traceability matrix, orphan assessment, duplicate/conflict mapping analysis, or traceability closure is claimed.

Next bounded task: extract all requirement identifiers and verbatim candidate text from the approved source members in the exact `cb639…` ZIP; reconcile the count, stable IDs, duplicates, and wording against Catalog v1.0/source registers; record per-clause member/hash provenance and unresolved ambiguities in a verified inventory; then produce the requested matrix fields without inventing content, marking unapproved architecture mappings PROPOSED. Complete orphan, unlinked component/WP, dependency, criteria, verification-method/evidence, and approval-gap reviews. If IDs/text or Catalog relationship cannot be verified, stop only dependent matrix mapping and record the precise discrepancy.

PA-00B remains PARTIAL and not ready for PA-00C. Keep recorded closure, integrity verification, traceability closure, environment readiness, implementation authorization, verification, validation, and acceptance distinct. No role/permission, execution authorization, independent assessment, owner acceptance of PA-00B scope, or gate decision is established. Preserve order S0-G0 → G0 → … → G8 → G9 → G10; no gate is passed.

## Changes, preservation, verification

This DCR records the bounded audit and authorizes its documentary handoff only. Before these successor records were written, exact copies were preserved under `08_ARCHIVE/pre_PA-00B_part2_2026-10-25/`: README, authority register, execution ledger, latest task report, workspace manifest v2.5, and release manifest v1.13. Original supplied archives and source members remain unchanged. No ECR applies because no executable or operational artifact changed.

Commands/methods: PowerShell `Get-FileHash -Algorithm SHA256`, `Get-Item.Length`, `Import-Csv`, path existence checks, duplicate-path detection, .NET ZIP `OpenRead`, and opening/reading every member stream. Result: manifest counts above; all four ZIPs readable with zero unreadable members; both source archive copies match recorded `cb639…` identity; sidecar bindings verified. A targeted member comparison of source-to-derivatives found unmatched names/control-member differences, but was not complete enough to certify an exact normalized difference count. No application tests were applicable or run.

The current manifests remain discrepant and are not repaired by this DCR. This handoff is not a release-integrity pass, traceability closure, environment readiness decision, implementation authorization, verification/validation, acceptance, or gate decision.
