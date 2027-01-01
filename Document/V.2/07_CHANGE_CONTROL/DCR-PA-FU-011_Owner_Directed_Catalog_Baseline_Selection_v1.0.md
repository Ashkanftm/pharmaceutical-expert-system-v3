# Document Change Record — Owner-Directed Catalog Baseline Selection

Record ID: DCR-PA-FU-011
Version: 1.0
Date: 2026-10-24
Status: EXECUTED / DOCUMENTARILY VERIFIED
Predecessor: DCR-PA-FU-008 and DCR-PA-FU-009 (historical comparison records retained)
Authority: Explicit owner instruction in this conversation on 2026-10-24
Scope: Active Project Catalog baseline selection and associated workspace control records

## Owner decision

The owner explicitly directed that `03_Project_Catalog_v1.0_CONTENT_REISSUE.docx` be treated as the main owner-approved reference baseline for the Project Catalog and that all other Catalog versions be dismissed as active baselines and treated as historical. This decision supersedes prior PA-FU-03 statements that the owner's agreement was context-only and did not select a version/status.

## Selected baseline identity

- Logical identity: Document 03 — Project Catalog, v1.0
- Exact workspace path: `owner files\\Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)\\release\\03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`
- Byte size: 78508
- SHA-256: `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`
- Provenance: selected Catalog member supplied in the owner-approved v2.2 workspace bundle under `owner files/`; existing PA-FU-03 comparison records identify the same 78,508-byte v1.0 member and SHA-256.
- Decision status: OWNER-APPROVED ACTIVE REFERENCE BASELINE, by explicit owner decision recorded here.
- All other Catalog versions and copies: HISTORICAL / NON-CONTROLLING FOR ACTIVE BASELINE SELECTION. They remain preserved and unchanged.

## Scope and limits

This is an explicit owner decision selecting the active Catalog baseline. It does not rewrite any Catalog file, establish a historical semantic diff against unavailable v0.8/v0.9 bytes, or certify scientific validity, application implementation, testing, or regulatory compliance. Other copies with the same v1.0 bytes may be preserved as provenance copies but are not separate active baselines.

The Master Project Documentation Package v2.2 and its package-level source-control records remain separate controlled artifacts; this Catalog decision does not silently rewrite or supersede the package itself, the Roadmap, or other governing documents. Where package metadata or historical Catalog text contains differing status statements, the current workspace baseline-selection decision in this DCR and the current authority/version register control which Catalog version is used going forward.

## Controlled changes

1. Registered the exact Catalog path, byte size, SHA-256, and owner-decision authority in the authority/version register.
2. Marked prior Catalog comparison authority rows as historical/superseded for active baseline selection.
3. Updated GAP-04 to RESOLVED BY EXPLICIT OWNER BASELINE DECISION and removed the prior “context-only / no version-status decision” disposition from current records.
4. Updated the current owner decision/delegation record, delegated approval/closeout record, PA-FU resolution/evidence record, current release index, execution ledger, and task report.
5. Created pre-edit snapshots of mutable control records under `08_ARCHIVE\\pre_catalog_owner_baseline_decision_2026-10-24`.
6. Reconciled the PA-FU release manifest and canonical workspace artifact manifest to the resulting file sizes and SHA-256 values.

## Verification

- Re-read the selected Catalog bytes and recomputed SHA-256: 78508 bytes; `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`.
- Verified unique authority IDs and the active/historical status wording in the updated authority/version register.
- Verified GAP-04's status and disposition against this DCR.
- Verified current decision/closeout/resolution/release/report cross-references to DCR-PA-FU-011.
- Recomputed final sizes and SHA-256 for populated entries in both manifests; current workspace entries are checked against the files in this package.
- Catalog source bytes were not modified. Historical files and pre-edit snapshots were preserved.

## Result

The Catalog baseline-selection issue is CLOSED by explicit owner decision and recorded control updates. PA-FU-03's prior available-content comparison remains historical evidence, not a prerequisite to the owner's baseline selection. This decision does not alter PA-00B readiness: the existing recommendation remains NOT READY for implementation or canonical gate entry; no gate is passed.
