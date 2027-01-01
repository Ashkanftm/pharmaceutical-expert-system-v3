# PA-00B-016 Owner-Directed Disposition Verification Receipt v1.0

Date: 2026-10-26. Scope: generated disposition and two registers only. PowerShell commands were run from `D:\Molecule to Market`; output root is `V.2/06_REPORTS`.

## Results

| Check | Result | Exit |
|---|---|---:|
| Target root | `D:\Molecule to Market\V.2` exists | 0 |
| Requested absent evidence path | `V.2/06_REPORTS/PhaseA_Evidence_20261026/g0_conflict_assessment.md` absent; Phase A consolidated report reviewed instead | 1 (Test-Path false) |
| Matrix v1.6 pre/post | 447,689 bytes; SHA-256 `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e`; unchanged | 0 |
| Matrix CSV parse | 174 rows; 174 unique IDs; 174 `Original_Matrix_Text` unresolved placeholders | 0 |
| Git status at root and V.2 | Both fail: not a Git repository; exit 128 each | 128 |
| New status CSV parse | PASS: both new CSVs parse; status rows=5, conflict/risk/dependency rows=15; manifest rows=5, missing=0, mismatches=0; all five artifacts hashed | â€” |
| New artifact hashes | In manifest below; self-excluded | â€” |

The v3.0 receipt reports earlier Git failures and 45-file documentary snapshot verification. This task did not recompute that whole snapshot; it does not elevate that set to executable baseline. The `CreateProcessWithLogonW failed: 267` failure is reported from existing environment evidence and was not retried. No app execution/build, dependencies, data, Git initialization, ACL operations, or gate evaluation occurred.

## Protected historical file hashes

Captured before and after generation; equality confirms unchanged bytes.

| File | Bytes | SHA-256 |
|---|---:|---|
| Matrix v1.6 | 447689 | `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e` |
| PA-00B-016 Task Report v3.0 | 2831 | `8cea9c9b3ee095df9617d0de85d7567d4e20af4fd866d0d7b5348f49378f21af` |
| PA-00B-016 Gate Assessment v3.0 | 3744 | `c26e0854bb87ba8651fa33945fb67d494be1b60549d945aa08815f8de577773a` |
| PA-00B-012 Decision | 4632 | `c6d7a1a7c706beee27c9d548bdaf859d9d6ef23d071a7028245060cb0d1659aa` |
| PA-00B-013 Decision | 4991 | `5f0b3b40dbc49e3cbb0a2c35ccaf0bd036562385fabf92f39755a13f35004da0` |
| PA-00A Derived Archive Disposition | 3826 | `06ea2ddd4c8adecb324d1cb641c09e2735b98bbf12cba7835062c2d2fbdb5f38` |


## Scope limitations

This receipt verifies documentary structure and bytes only. It is not a source approval, gate decision, independent review, data-rights disposition, WP-00 acceptance, application verification, or authorization. Git status has no repository context. No protected canonical gate register was edited.



