# Verification Receipt — 2026-10-26

Package-only verification after bounded remediation. Canonical authority, decision, role, resource, independent-review, source-reconciliation, README and receipt files were read back after writes.

Package contains 18 files including the manifest; PACKAGE_SHA256_MANIFEST.csv covers the other 17. Each row was recomputed against filename, byte length and SHA-256: 17/17 matched. Duplicate manifest filenames: 0. Manifest excludes itself; its SHA-256 is reported by the final verification command to avoid a circular receipt/hash dependency.

Import-Csv parsing: criterion matrix 9 data rows / 8 columns; role register 7 rows / 6 columns; risk register 6 rows / 9 columns; hash manifest 17 rows / 3 columns. Matrix contains blank fields where evidence remains incomplete. No duplicate manifest filenames. One earlier validation helper errored because this PowerShell version does not support Select-Object -Join; corrected Import-Csv checks completed with no hash mismatch output.

Baseline checks: workspace manifest v2.5 has five discrepant rows (three later versions identified by DCR-PA-00B-002, one intentional self-hash exclusion, one unresolved report row). Release manifest v1.13 has two rows (one unresolved report row, one intentional self-hash exclusion). Exact values/dispositions are in file 13. Both source archive copies were accessible and rehashed to 507602 bytes, SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46.

Get-Acl and icacls succeeded for project and target. Inherited Authenticated Users Modify on parent and CodexSandboxUsers Modify on project/target were observed. Error 267 did not reproduce from D: workspace root. Write/delete probe was blocked by execution policy and was not tested. No ACL/Supervisor change made or justified.

Second pass is an AI documentary review, not a qualified-person appointment, specialist opinion, or PASS. Professor is delegated decision recorder/decider and preparer; assessor remains distinct and UNASSIGNED. Specialists, resource owner/permission grantor, and custodian remain unassigned/unverified. S0-G0 is recorded HOLD/BLOCKED. No application tests were run or applicable.

