# Source Baseline Reconciliation Issues

**Status:** OPEN; no governing record or manifest modified. Compared the pre-part-4 workspace manifest v2.5 at 08_ARCHIVEpre_PA-00B_part4_2026-10-25/workspace_manifest_v2.5_pre_part4.csv and release manifest v1.13 at 05_EVIDENCE/PA-FU_owner_decision_release_manifest_v1.13.csv with current files. Expected values are transcribed from manifest rows; actual values were recomputed. SHA-256 values shown. These are workspace/release manifest issues, separate from source archive disposition.

## Workspace manifest v2.5: five discrepancy rows

| Path | Expected bytes / hash | Actual bytes / hash | Disposition |
|---|---|---|---|
| README.md | 2058 / 6e90172faa1571f10355196928cfe92a9e102f3c01ec3561e3c5b23322fccc4c | 2524 / 0952448c3f735de59907542c59d4ebbedb97cea03c3250eee0fc0c930c05fcdb | Later README identified by DCR-PA-00B-002; v2.5 historical. |
| 00_GOVERNANCE/PA-00A_authority_version_register.csv | 40156 / dcf2da3c75cf5804be0c162f5b47186fac078b4b242c4ab1f4cf8c579bad5a75 | 42901 / dbd2cd3aff4237ca84818c6204b5145b838c4d09610e030038f9ccbf8193cd02 | Later register through AUTH-155 identified by DCR-PA-00B-002; v2.5 historical. |
| 05_EVIDENCE/PA-00A_artifact_manifest.csv | blank / blank (self-hash excluded) | 71698 / dc9445e359e52d247447871145a6ca87a339c37bd1c53b96236b4578004367a1 | Intentional self-hash exclusion, not content mismatch. |
| 06_REPORTS/PA-00A_execution_ledger.md | 51159 / 47d8d7496df09c8dfc6b3a6ac1058ac0d0ecb3dd9fcbec187ad052e9e4f5add25 | 52885 / 198445004d37a558659ae05b48842ed6ceadccedfa5a796e64d66dc472758241 | Later ledger through DCR-PA-00B-002 identified; v2.5 historical. |
| reports/latest_task_report.md | 7457 / 1d532e33b7ef0f772ee8d61e98e1f7c1fb1d47cb86ed25ad6c21c1cdc45c1f71 | 6275 / 4fbf4301729eb8752254f161bb853a1462e2659d80de1cae6d19223029bae077 | Unresolved: current report differs from archived pre-DCR report; no successor binding established. |

## Release manifest v1.13: two discrepancy rows

| Path | Expected bytes / hash | Actual bytes / hash | Disposition |
|---|---|---|---|
| reports/latest_task_report.md | 7325 / 63d68dcc92a778d799de8fe9e02fb15aca509bbe3071dd051a91469972ef5a69 | 6275 / 4fbf4301729eb8752254f161bb853a1462e2659d80de1cae6d19223029bae077 | Unresolved; current report does not match v1.13; do not edit manifest here. |
| 05_EVIDENCE/PA-FU_owner_decision_release_manifest_v1.13.csv | blank / blank (self-hash excluded) | 32126 / edac3f904d0661cf986573572030d776646897dbfe5c37c199eedd0dcb388005 | Intentional self-hash exclusion, not content mismatch. |

## Source archive disposition, separately

Both source archive copies under 01_SOURCE_BASELINE/source_packages were accessible and rehashed: 507602 bytes, SHA-256 cb6398530bb72a8972ef987d73103620e298931c3592ca0615b8d001626d3c46. This confirms identity only. Lineage distinguishes 584... (PA-00A derivative selection) and 090... (sidecar-bound archive); approval transfer to divergent members is unresolved. No archive changed.

No project-wide manifest, source archive, application file, or protected control was modified. Any governing reconciliation requires a separately versioned authorized ECR/change record.
