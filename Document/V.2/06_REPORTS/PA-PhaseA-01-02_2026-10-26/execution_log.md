# Execution log — workstreams 01 and 02

All commands ran from `D:\Molecule to Market\V.2`. Exit codes are PowerShell process results unless noted. No source file was written. Python execution was unavailable. No successor ZIP was produced.

## Commands attempted and outcomes

| # | Command/action | Result / exit |
|---|---|---|
| 1 | `Get-Location; Get-ChildItem -Force -Name` | 0 — confirmed workspace and top-level folders. |
| 2 | Test named archive/governance/report/evidence paths and list item metadata | 0 — all requested paths found. |
| 3 | Enumerate S0-G0 evidence package files | 0 — found package variants and matrices. |
| 4 | `Select-String` headings/criteria and import S0-G0 matrix/report excerpts | 0 — relevant passages read; terminal output truncated, then targeted re-reads used. |
| 5 | Python stdlib ZIP/hash script piped to `python -` | 1 — `python.exe` could not run (system access failure). |
| 6 | Read PA-00B-017, 012/013 dispositions, S0-G0 matrix/decision/readme excerpts | 0 — ordering and status conflicts recorded. |
| 7 | Hash original archive files with `Get-FileHash`; inspect first archive ZIP entries | 0 — supplied outer byte lengths/hashes match; ZIP lists 22 entries. |
| 8 | Extract approval record and version register from both archives | 0 — first has approval record/register; second lacks named approval record. |
| 9 | First member-hash attempt with `[Convert]::ToHexString`, temp path via `$env:TEMP` | 1 — unsupported API and null TEMP variable; no output file created. |
| 10 | Create requested output folder and generate source manifest/diff using ZIP classes, without loading compression assembly | 1 — type not found; empty CSVs were transiently written. |
| 11 | Load `System.IO.Compression.FileSystem`; regenerate manifest and diff from original ZIPs | 0 — 44 manifest rows and 44 diff rows (two sides for 22 changed names). |
| 12 | Read Roadmap v1.7 DOCX text via .NET ZIP/XML; inspect headings in evidence folder | 0 — canonical order and roadmap limitations found. |
| 13 | Write `g0_evidence_to_criterion.csv` | 0 — six criterion/scope records. |
| 14 | Write `archive_reconciliation.md` and `g0_conflict_assessment.md` | 0. |
| 15 | First combined validation/hash command | 1 — PowerShell parser rejected empty pipeline element; no source/output changes. |
| 16 | Reopen three CSVs, inventory output sizes/SHA-256, hash nine named original inputs | 0 — CSV row counts 44, 44, 6; output sizes/hashes below. |
| 17 | This execution-log write | 0 — created in requested folder. |
| 18 | Final validation of all deliverables and log hash | pending at log authoring; results recorded in this file's accompanying final response after the command. |

## Created files and integrity

SHA-256 values below are computed over final file bytes. The execution log hash is necessarily reported in the final response because adding it to itself would change it.

| File | Bytes | SHA-256 |
|---|---:|---|
| `archive_member_diff.csv` | 6212 | `f131c838b7b39763cc463dd4a364ec1f9ed91ade975c43bf878c8f3d5328691b` |
| `source_member_manifest.csv` | 8265 | `1f87058b1b026fad0b0823ecd34cc57f6d9932b0b4d8b3221cb5e6e85de31bcb` |
| `archive_reconciliation.md` | 1772 | `66ba585a2e90cd46840dfe8e3e1207d0f33b0afe4e6842bb411f958fec74e90a` |
| `g0_evidence_to_criterion.csv` | 2777 | `84ae8e693511a6b7e59dcb81376ffbd276c87495f5b5b9a3d7f5fb5a25713d67` |
| `g0_conflict_assessment.md` | 3050 | `8bc372d6c6c5ade75079f653b8766b2c78facc3c4ac45ee1d4198ce3982bb974` |

The full listed-source set below was hashed after all reads and matched its final values; the five narrative evidence files were not hashed before the first read, so an actual before/after comparison is unavailable for those five. Both archive hashes were captured before and after and are equal.

## Original input hashes

The archives' before identities were captured in the initial read and match the final values below. For the other named inputs, no dedicated pre-read hash snapshot was saved before reading; their hashes below are the post-work verification values. They were only read, so no task action targeted them for mutation, but this limitation means a separate before/after comparison is unavailable for those files.

| Original | Bytes | SHA-256 after |
|---|---:|---|
| `08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1).zip` | 508950 | `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8` |
| `08_ARCHIVE/derived_releases/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED.zip` | 509997 | `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72` |
| `00_GOVERNANCE/roadmap/DOC-05_Project_Roadmap_v1.7_OWNER_APPROVED_CURRENT.docx` | 68789 | `3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75` |
| `00_GOVERNANCE/roadmap/Gate_Definition_and_Ordering_Decision_Record_GDODR-2026-10-23_v1.0.md` | 18257 | `264e284160a7ac4d5149a17752af9393b51bbe2f2e154d051d413bf11bd180b8` |
| `06_REPORTS/PA-00B-012_Baseline_and_G0_Decision_v1.0.md` | 4632 | `c6d7a1a7c706beee27c9d548bdaf859d9d6ef23d071a7028245060cb0d1659aa` |
| `06_REPORTS/PA-00B-013_G0_Decision_v1.0.md` | 4991 | `5f0b3b40dbc49e3cbb0a2c35ccaf0bd036562385fabf92f39755a13f35004da0` |
| `06_REPORTS/PA-00B-017_Final_Reconciliation_Report_v1.0.md` | 6537 | `b10153b0a3eeccb0ebcb1593a284e0cdfe2d2dc24c520ee77ac56f4b3a52b34c` |
| `06_REPORTS/PA-00B-012_Final_Disposition_Report_v1.0.md` | 1203 | `df7329c8a85b66517c9dfa60d3405370d85c7de8ff5aa1f43820e3e39de6e353` |
| `06_REPORTS/PA-00B-013_Final_Disposition_Report_v1.0.md` | 1352 | `c0cfd1f84c3829a6672d0911d09039c8f7c5d280c94b7207ad494047ee570d47` |

Limitations: only relevant headings and criteria passages were extracted from the DOCX and reports; no full body reproduction. Member authority/approval scope remains conflicted. CSV reopen validated parseability/row counts; ZIP reopening and streamed member hashing generated the manifest, but successor ZIP verification is inapplicable because no successor was built.

