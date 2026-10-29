# ECR-PA-00B-007 — Changed Files and Verification Record

Companion evidence record for `ECR-PA-00B-007_Owner_Directed_Hobby_Scope_and_S0G0_Disposition_v1.0.md`.

## New controlled files

- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/14_OWNER_SCOPE_AUTHORIZATION.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/00_README_SCOPE_STATUS_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/01_S0G0_CRITERION_EVIDENCE_MATRIX_v2.csv`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/02_OWNER_DELEGATION_AND_S0G0_AUTHORITY_RECORD_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/03_RESOURCE_AUTHORITY_AND_PERMISSION_RECORD_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/04_ROLE_RESPONSIBILITY_REGISTER_v2.csv`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/06_SECURITY_PRIVACY_DATA_RIGHTS_ASSESSMENT_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/07_RISK_AND_CONFLICT_REGISTER_v2.csv`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/08_SOURCE_BASELINE_DISPOSITION_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/09_S0G0_DECISION_RECORD_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/11_VERIFICATION_RECEIPT_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/13_SOURCE_BASELINE_RECONCILIATION_v2.md`
- `06_REPORTS/PA-00B_S0G0_Evidence_Package_20261026/PACKAGE_SHA256_MANIFEST_v2.0.csv`
- `07_CHANGE_CONTROL/ECR-PA-00B-007_Changed_Files_and_Verification_v1.0.md`
- `reports/latest_task_report.md` was not changed because OS access denied writing protected file. Original copy is retained under the archive folder below.

## Preserved versions

Before edits, the 18 artifacts in the then-current package manifest v1.0 were copied to `08_ARCHIVE/pre_ECR-PA-00B-007_2026-10-26/PA-00B_S0G0_Evidence_Package_20261026/`. SHA-256 comparison of all 18 manifest-listed files against the preserved copies: zero mismatches. The earlier exact package manifest copy is present there under its original name `PACKAGE_SHA256_MANIFEST_v2.0.csv` (22 bytes in source at capture; package manifest v1.0 placeholder). Existing source versions and archive candidates were not edited. The current package manifest v2.0 binds 31 other package artifacts and validates with zero missing/size/hash mismatches; size 3,596 bytes, SHA-256 `4ce423e1a97066da4c145db020df942700a72ca5c1ea2f3b9c5ea5133b91bfcd`.

The original task report remains 6,275 bytes / `4fbf4301729eb8752254f161bb853a1462e2659d80de1cae6d19223029bae077`; its archive copy hash matches. Attempted report write failed with Access denied while trying to modify the protected file; no content was written. No ACL change was attempted or made.

## Commands and outcomes

All commands were run in PowerShell from `D:\Molecule to Market\V.2`; successful checks exited 0 unless noted.

- `Get-FileHash -Algorithm SHA256` and `Get-Item.Length` on candidate archives: PASS. cb639 507,602 bytes / `cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46`; 584 509,997 / `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; 090 508,950 / `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`. Distinct hashes preserved.
- `Get-FileHash` on DOC-05 v1.7, GDODR v1.0, Requirements v1.3: PASS; hashes equal recorded baselines.
- `Import-Csv` and uniqueness/count checks: PASS; 9 criteria, 7 roles, 6 risk/conflict rows.
- Package manifest recomputation: PASS; 31 unique entries, zero missing or mismatched size/hash rows. The manifest excludes itself to avoid circularity.
- Predecessor preservation comparison: PASS; 18/18 entries match.
- `Get-Content`/OOXML XML extraction of Roadmap v1.7 after loading `System.IO.Compression.FileSystem`: PASS for text statements confirming S0-G0 scope/order. First attempt before assembly load failed; corrected attempt succeeded.
- Attempt to update `reports/latest_task_report.md`: FAIL, OS Access denied before write; predecessor copy/hash preserved.
- Application tests/build: not applicable; no application files or behavior changed.

## Findings and residual defects

The 090 archive's sidecar and internal manifest support exact byte identity and OWNER-APPROVED status, while the extracted v2.2 version register conflicts by showing package approval pending and Documents 06–09 proposed. The conflict is documented; no unsupported approval conclusion is used. Historical v2.5 workspace manifest and v1.13 release manifest remain unchanged; the former's reported five discrepancy/self rows and latter's duplicate README/report-hash/self-row issues are not repaired. `reports/latest_task_report.md` hash remains the historical 6,275-byte identity above.

Disposition: limited low-risk preparatory proceed under owner instruction. S0-G0 is NOT PASSED and G0 NOT ENTERED. No independent review, specialist clearance, legal/data-rights clearance, effective OS permission, or feature work is claimed.
