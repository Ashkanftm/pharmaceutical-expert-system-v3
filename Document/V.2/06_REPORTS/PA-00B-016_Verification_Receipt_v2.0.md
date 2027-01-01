# PA-00B-016 Verification Receipt v2.0

Date: 2026-10-26. Working directory was `D:\Molecule to Market`; no command used V.2 as process working directory. PowerShell 5.1.26100.9711, CLR 4.0.30319.42000.

## Executed checks and results

| Command/method | Result | Exit |
|---|---|---:|
| `Get-FileHash -Algorithm SHA256` and `Get-Item.Length` on archive 090 at `08_ARCHIVE/derived_releases/... (1).zip` | 508950 bytes; `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`; matches external APR sidecar and verification JSON | 0 |
| Same on archive 584 | 509997 bytes; `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; distinct derivative | 0 |
| `Get-Content` sidecar, verification JSON, embedded approval record, current source inventory and DCR-014/015 | 090 explicitly owner-approved at package scope; embedded version register and current source records conflict | 0 |
| PowerShell `.NET ZipFile.OpenRead` → Catalog member stream → DOCX `ZipArchive` → `word/document.xml` → `XmlDocument` XPath `//w:body/w:p` | 876 paragraphs; paragraph-order `w:t` concatenation succeeds | 0 |
| `Import-Csv` matrix v1.6 and canonical heading set comparison | 174 rows/unique matrix IDs; 174 unique Catalog IDs; zero missing/extra. 180 headings including C01 x4 and C04/C05/C06 x2 each | 0 |
| `Get-FileHash` for Catalog member and matrix | Catalog 78508 bytes, `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; matrix 447689 bytes, `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e` | 0 |
| `git status --short --branch` at workspace root | Not a Git repository; no candidate revision established | 128 |
| Manifest verification: parse CSV; recompute size/hash for each listed artifact | 4 rows, all 4 sizes and hashes match; manifest self-excluded; manifest SHA-256 `FC496B97BE6F8188B2B7E35F0AE92EDC41147C8489394F517EC8346DE5719737` | 0 |

The prior v1.0 attempt reported ZIP types unavailable. The environment is PowerShell 5.1; `Add-Type -AssemblyName System.IO.Compression.FileSystem` exposes `ZipFile` and `ZipArchive`. The XML body paragraph extraction is reproducible. This does not resolve source applicability or certify all-row canonical text equivalence. No wording difference count is claimed.

## New artifact hashes

| Path | Bytes | SHA-256 |
|---|---:|---|
| `07_CHANGE_CONTROL/DCR-PA-00B-016_Bounded_Evidence_Remediation_v2.0.md` | 2850 | `7da4cb8c6916ebfb00e85489757479f35b79434a1e8c0a8ef893781618b1a83d` |
| `06_REPORTS/PA-00B-016_Row_Comparison_v2.0.md` | 3442 | `00d9c291a6bea9991400392447ceb9c63f4478c36999a51f3fe5c0ffcb46f079` |
| `06_REPORTS/PA-00B-016_Gate_Assessment_v2.0.md` | 5142 | `3e798bbfca10336064893b2891b4eb286c9695f3dd52be5ac5b2576721c0f955` |
| `06_REPORTS/PA-00B-016_Final_Remediation_Disposition_v2.0.md` | 4435 | `714ede8ed1e4ab70ea3ac7ec1ca155469e52cddda9cf04cb67b150551c9e5cbe` |
| `06_REPORTS/PA-00B-016_Manifest_v2.0.csv` | 944 | `930fd8b236bf698a19c11485658aa5d1b61326094f1e51832ed74c87b904568f` |

Manifest verification: imported four rows, recomputed all four listed artifact sizes and SHA-256 values after finalization; mismatches 0. Manifest self-excludes; receipt self-hash excluded. Existing `reports/latest_task_report.md` was not modified.
