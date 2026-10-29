# PA-00B-015 Verification Receipt v1.0

Scope: PA-00B-015 DCR, PA-00C entry work package, and status authority register only. This is not full project manifest validation.

| Check | Command/method | Result | Exit code |
|---|---|---|---:|
| CSV parsing | PowerShell `Import-Csv` on `PA-00B-015_Status_Authority_Register_v1.0.csv` | 10 data rows; expected 8 columns; parsed successfully | 0 |
| Status/sequence assertions | PowerShell literal checks for administrative closure, no evidence closure, S0-G0 boundary, canonical order, PA-00C unauthorized, no code implementation, and PA-00D/PA-01 planned only | All seven assertions true | 0 |
| Referenced path existence | `Test-Path -LiteralPath` for approved Roadmap v1.7, PA-00B-014 conflict register, and this DCR | All three paths exist | 0 |
| Artifact size/hash | `Get-Item` and `Get-FileHash -Algorithm SHA256` | Values below | 0 |
| CSV validation attempt 1 | Combined check incorrectly used `Get-ChildItem -LiteralPath` with wildcard patterns | Validation outputs had succeeded before final inventory command failed; rerun corrected command above | 1 |
| CSV validation attempt 2 | Wrapper input had unescaped quote and failed before command execution | No shell command executed | N/A (tool wrapper syntax failure) |

## Immutable artifact identities

| Path | Bytes | SHA-256 |
|---|---:|---|
| `07_CHANGE_CONTROL/DCR-PA-00B-015_Administrative_Closure_and_PA-00C_Entry_Assessment_v1.0.md` | 12794 | `d97c0b2e55a435b5003d86c3d6d24e29ef73fb63767ed63bedaff3aff04a63a8` |
| `06_REPORTS/PA-00C_Entry_Assessment_Work_Package_v1.0.md` | 5405 | `2bbd63bad5d5733348056fa21fb49e7e02117eaffa75b72ed2d2a2c4dfc4b653` |
| `06_REPORTS/PA-00B-015_Status_Authority_Register_v1.0.csv` | 3700 | `398bdd3883c0a4645930a9fc1ccf1ed9a6d05024c7a8406a9a008204413a2e6f` |
| `06_REPORTS/PA-00B-015_Task_Report_v1.0.md` | 5038 | `fa67839e7b10ccc2b50fa0d1be94acdf06f6c9e99df8e79fb6688ec3edb34778` |

The existing PA-00B-014 conflict register CSV imported successfully earlier in the same PowerShell verification session: 9 rows and 10 columns, exit 0. This receipt does not hash mutable reports or assert freshness/completeness of prior manifests. Markdown links are relative paths and were checked for referenced target existence where listed; general external-link validation was not run. No code/build/application tests or gate assessment were run.
