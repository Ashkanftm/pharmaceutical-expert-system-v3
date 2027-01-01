# PA-00B-016 Task Report v3.0

Date: 2026-10-26. Status: DOCUMENTARY REMEDIATION EXECUTED; PROJECT ACCEPTANCE NOT CLAIMED.

## Executed and verified

The target `D:\Molecule to Market\V.2` exists. It contains no `.git`; Git status and rev-parse fail with exit 128. PowerShell 5.1.26100.9711, CLR 4.0.30319.42000, Windows NT 10.0.26200.0, and Git 2.55.0.windows.5 were observed. The archive sidecar and JSON contents were read; archive identities were recomputed as 090 (508950 bytes, SHA-256 `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`) and 584 (509997 bytes, SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`). Sidecar hash is `c3a639d0b08bdece90361485e022abf81a836cb77e6381998270a23e62c9fa4c`; verification JSON hash is `edf8c7726b5a1f2ada369817cbdae26667fc3242761f239cc6610462994f0864`. The 090 Catalog member identity is recorded as 78508 bytes, SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; matrix v1.6 is 447689 bytes, SHA-256 `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e`.

The existing snapshot manifest has 45 entries; 45 exist and match listed byte sizes and SHA-256 values, with zero missing and zero mismatches. Catalog extraction used PowerShell/.NET ZIP and XML APIs, read `word/document.xml`, and concatenated paragraph descendant `w:t` runs. It found 876 body paragraphs and 174 distinct IDs mentioned. Matrix v1.6 has 174 rows and 174 unique IDs. The dataset records one row per matrix ID; nine IDs contain multiple ID-bearing paragraphs and remain unresolved. This broad mention search is not a canonical heading extractor; exact wording differences are NOT DETERMINED.

## Authority and gate disposition

PA-00A’s 584 selection and the sidecar’s 090 approval binding conflict. The current task grants no binding decision delegation. Source authority request is proposed only. S0-G0 predecessor status needs competent applicability review. PA-00B-012 HOLD and PA-00B-013 PASS remain preserved as conflicting historical dispositions under DCR-014/-015. G0 is HOLD / NOT PASSED. No dataset was used; no rights are claimed; N/A for GAP-07 is proposed for competent review only.

## Verification limits and next actions

CSV parsing, row counts, source snapshot size/hash checks, output manifest verification, and final workspace status checks are recorded in the receipt. No application build/test, scientific validation, independent review, owner acceptance, or gate decision was performed. WP-00 remains incomplete: no repository/candidate revision or applicable dependency inventory. Competent owner/source authority must resolve archive applicability; a baseline custodian must supply the controlled candidate and dependencies; competent system/gate authority must review S0-G0 and record any G0 disposition.
