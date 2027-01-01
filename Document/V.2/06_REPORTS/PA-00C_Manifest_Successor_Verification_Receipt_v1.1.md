# PA-00C Manifest Successor Verification Receipt v1.1

Date: 2026-10-26  
Scope: PA-00C_Manifest_v1.1.csv lists ten PA-00C v1.0 and v1.1 reconciliation artifacts. The CSV and this receipt self-exclude.

| Check | Result | Exit |
|---|---|---:|
| Import legacy v1.0 manifest | 5 rows | 0 |
| Recompute legacy listed item sizes and SHA-256 | 5/5 match | 0 |
| Import successor v1.1 manifest and recompute all listed identities | 10 entries, all paths exist, zero size/hash mismatches | 0 |
| Verify Roadmap v1.7 SHA-256 | Matches approved value 3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75 | 0 |
| Verify GDODR v1.0 SHA-256 | Matches recorded value 264e284160a7ac4d5149a17752af9393b51bbe2f2e154d051d413bf11bd180b8 | 0 |

PA-00C remains NOT READY / NOT AUTHORIZED. The check verifies artifact identity and manifest scope only, not entry prerequisites or gate passage.
