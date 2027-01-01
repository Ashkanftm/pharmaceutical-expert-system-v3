# Owner-Directed Catalog Baseline Selection Report

Report ID: PA-FU-REPORT-2026-10-24-04
Version: 1.6
Date: 2026-10-24
Status: SUCCESS — OWNER-DIRECTED CATALOG BASELINE SELECTION RECORDED AND DOCUMENTARILY VERIFIED
Change record: DCR-PA-FU-011

## Objective and decision

Apply the owner's explicit instruction to make `03_Project_Catalog_v1.0_CONTENT_REISSUE.docx` the main owner-approved reference baseline for the Project Catalog and treat all other Catalog versions/copies as historical, not active baselines.

## Selected baseline

- Exact workspace path: `owner files\\Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)\\release\\03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`
- Logical identity: Document 03 — Project Catalog, v1.0
- Size: 78508 bytes
- SHA-256: `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`
- Status: OWNER-APPROVED ACTIVE REFERENCE BASELINE by explicit owner decision
- Change authority: DCR-PA-FU-011; authority register AUTH-81

## Controlled records changed

- `00_GOVERNANCE/PA-00A_authority_version_register.csv` — registered selected baseline, marked prior comparison authority historical, and registered current records.
- `03_RISK_AND_DEPENDENCIES/PA-00A_conflict_gap_register.csv` — resolved GAP-04 under explicit owner baseline decision.
- `00_GOVERNANCE/PA-FU_Owner_Decision_and_Delegation_Record_v1.2.md`
- `00_GOVERNANCE/PA-FU_Delegated_Owner_Approval_and_Closeout_Record_v1.2.md`
- `07_CHANGE_CONTROL/PA-FU_resolution_and_evidence_record_v1.6.md`
- `07_CHANGE_CONTROL/DCR-PA-FU-011_Owner_Directed_Catalog_Baseline_Selection_v1.0.md`
- `05_EVIDENCE/PA-FU_owner_decision_release_v1.8.md` and release manifest v1.6
- `06_REPORTS/PA-00A_execution_ledger.md`
- `05_EVIDENCE/PA-00A_artifact_manifest.csv` (v1.8)
- `reports/latest_task_report.md`
- Exact pre-edit snapshots under `08_ARCHIVE\\pre_catalog_owner_baseline_decision_2026-10-24`.

## Verification performed

1. Re-read selected Catalog file; confirmed 78508 bytes and SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`.
2. Checked the authority register contains one explicit active Catalog baseline entry and that prior PA-FU-03 comparison authority is historical for active baseline selection.
3. Checked GAP-04 status and disposition against DCR-PA-FU-011.
4. Checked current decision, closeout, resolution, release-index, ledger, and report cross-references.
5. Recomputed final byte sizes and SHA-256 values for all populated rows in the PA-FU release manifest and canonical workspace artifact manifest.
6. Confirmed Catalog source files were not modified and pre-edit mutable control records were preserved.

## Scope limits and readiness

No application feature, code, or executable configuration was changed. No application or scientific test was run. No scientific validity, regulatory compliance, independent review, or canonical gate passage is claimed. The separate Master Project Documentation Package v2.2 remains unchanged. PA-00B readiness remains NOT READY for implementation or canonical gate entry under the existing readiness assessment.
