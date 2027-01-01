# PA-00B-016 Verification Receipt v3.0

Date: 2026-10-26. Checks are documentary. Git failures are expected observations, not successful repository checks.

| Check | Result | Exit |
|---|---|---:|
| Target root | `D:\Molecule to Market\V.2` exists; no `.git` directory | 0 |
| Git status and rev-parse at workspace root and V.2 | Both report “not a git repository”; no branch, HEAD, or worktree state available | 128 |
| Archive candidate hashes | 090 = 508950 bytes / `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`; 584 = 509997 / `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72` | 0 |
| Sidecar/JSON identity | Sidecar = 825 bytes / `c3a639d0b08bdece90361485e022abf81a836cb77e6381998270a23e62c9fa4c`; JSON = 566 / `edf8c7726b5a1f2ada369817cbdae26667fc3242761f239cc6610462994f0864`; both bind 090 per contents | 0 |
| Existing snapshot manifest | 45 entries; missing 0; size/hash mismatches 0 | 0 |
| Catalog extraction | Nested DOCX `word/document.xml`; 876 body paragraphs; 174 IDs mentioned using descendant `w:t` concatenation | 0 |
| Matrix/row evidence | v1.6 = 174 rows/174 unique IDs; comparison = 174 rows/174 unique IDs; nine IDs have multiple ID-bearing paragraph candidates, 165 have one | 0 |
| Generated CSV parsing | Source inventory 6; comparison 174; snapshot manifest 45; conflict/gap 7; dependencies 7; risks 5 | 0 |
| New artifact manifest | 10 listed artifacts; missing 0; mismatches 0. SHA-256 `ba50efe3e099ae48921e052597d084685e27034805389d309ed342ef37cfe1b6`, 1781 bytes; self-excluded | 0 |
| Canonical matrix preservation | v1.6 SHA-256 remains `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e` | 0 |

## Limitations

The Catalog ID search is paragraph-level mention detection, not a validated canonical-heading parser. Repeated-ID candidates include headings and explanatory/status prose. Source authority conflict prevents approving a controlling source occurrence. Wording differences are NOT DETERMINED; no zero-difference or acceptance claim is made. No Git revision, application candidate, dependency lockfile, complete environment inventory, independent review, dataset rights, validation, or gate decision was established. The existing 45-file manifest is a documentary snapshot only. No protected canonical register, ACL, code, or feature was changed. No pre-existing artifact was overwritten.
