# ECR-PA-00B-010 — Clean Rebuild Documentary Snapshot

Task ID: PA-00B-CLEAN-REBUILD-SNAPSHOT-2026-10-26-01  
Version: 1.0  
Status: EXECUTED — documentary/source reconciliation and snapshot only.  
Authority: Current user explicitly authorized source-baseline and approval-scope resolution, traceability, and reproducible project snapshot.  
Predecessor: ECR-PA-00B-009 v1.0; DCR-PA-00B-008 v1.0; matrix v1.2.  

## Scope and change log

Created append-only successor decision, source inventory, matrix, conflict/gap, dependency, risk, and reproducibility records in `06_REPORTS`, `01_SOURCE_BASELINE`, and `09_SNAPSHOT_PA-00B-010`. Original matrix v1.2 and all prior source/approval records remain unchanged. No app files/features, credentials, controls, ACLs, historical approved records, or external resources were changed.

1. Recomputed candidate archive sizes and SHA-256; inspected ZIP members and source control records.
2. Recorded package-level baseline and member-level status separately, retaining contradictory internal approval evidence.
3. Created controlled matrix successor v1.3 with conservative exact-text comparison and explicit unresolved closure fields.
4. Captured a filtered current project snapshot, environment/tool record, stable sorted SHA-256 manifest (manifest excludes itself), verification receipt, and local Git commit in a new snapshot directory.
5. Assessed G0 against the governing criteria; no gate status changed.

## Authority and limits

The task-authorized documentary decision selects sidecar-bound package bytes as the package-level baseline. It is a scoped evidence interpretation, not new owner approval or a claim that package approval changes any member status. Internal authority records conflict; differences and evidence are recorded in `06_REPORTS/PA-00B-010_Baseline_and_Approval_Scope_Decision_v1.0.md`. Catalog exact wording was accepted only where identifier and full extracted text exactly match the prior row; all other rows remain explicitly unresolved.

Snapshot excludes all candidate source ZIPs (including rejected/non-controlling variants), secrets and `.env` values, credentials, caches, transient logs, and Git metadata of the parent project. Excluded archive hashes remain in the decision/inventory records. Snapshot is a documentary baseline only; runtime reproducibility and application behavior are not claimed.

## Verification and disposition

See snapshot verification receipt and final disposition report. G0 remains HOLD / NOT PASSED: requirement wording/locator closure, source internal approval-scope conflict, historical manifest anomalies, and an authorized G0 decision remain outstanding. No implementation, build, app test, clinical use, regulatory compliance, scientific validation, or independent review is claimed.
