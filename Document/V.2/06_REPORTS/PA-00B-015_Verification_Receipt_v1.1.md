# PA-00B-015 Verification Receipt v1.1

Scope: successor verification of the final PA-00B-015 documentary artifact set only. PA-00C remains a proposed work package; this receipt does not establish eligibility, authorization, or execution. No application changes or gate changes were made, and no PA-00C execution occurred.

## Corrective record

The v1.0 receipt did not bind the finalized PA-00B-015 task report hash. Its validation attempt 1 failed at the final wildcard inventory step (exit 1), and attempt 2 failed in wrapper quoting before shell execution (no shell exit code). These are historical failures, corrected by successor checks below; they are not retroactively passes.

## Checks

| Check | Method | Result | Exit code |
|---|---|---|---:|
| Status register CSV | PowerShell Import-Csv; validate parsed columns and count | 10 data rows, 8 columns; pass | 0 |
| Conflict register CSV | PowerShell Import-Csv; validate parsed columns and count | 9 data rows, 10 columns; pass | 0 |
| Artifact size/SHA-256 | Get-Item and Get-FileHash -Algorithm SHA256, repeated after manifest write | All five manifest targets matched on reread; pass | 0 |
| Manifest structure | Import-Csv; verify five rows and required columns | Pass; manifest excludes itself explicitly | 0 |
| PA-00C scope wording | Review status register and work package | Work package proposal only; no eligibility or start claim | 0 |

## Immutable artifact identities

| Path | Bytes | SHA-256 |
|---|---:|---|
| 07_CHANGE_CONTROL/DCR-PA-00B-015_Administrative_Closure_and_PA-00C_Entry_Assessment_v1.0.md | 12794 | d97c0b2e55a435b5003d86c3d6d24e29ef73fb63767ed63bedaff3aff04a63a8 |
| 06_REPORTS/PA-00C_Entry_Assessment_Work_Package_v1.0.md | 5405 | 2bbd63bad5d5733348056fa21fb49e7e02117eaffa75b72ed2d2a2c4dfc4b653 |
| 06_REPORTS/PA-00B-015_Status_Authority_Register_v1.0.csv | 3700 | 398bdd3883c0a4645930a9fc1ccf1ed9a6d05024c7a8406a9a008204413a2e6f |
| 06_REPORTS/PA-00B-015_Task_Report_v1.0.md | 5038 | fa67839e7b10ccc2b50fa0d1be94acdf06f6c9e99df8e79fb6688ec3edb34778 |
| 06_REPORTS/PA-00B-015_Verification_Receipt_v1.1.md | recorded in v1.1 manifest | see manifest |

The manifest lists the four source artifacts above plus this receipt. It intentionally excludes PA-00B-015_Manifest_v1.1.csv itself to avoid self-hash circularity. No application tests, builds, or gate assessments were run.
