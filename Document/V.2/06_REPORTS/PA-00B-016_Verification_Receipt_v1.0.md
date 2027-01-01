# PA-00B-016 Verification Receipt v1.0

Date: 2026-10-26. Scope: read-only evidence checks and validation of this bounded documentary record. No gate decision, PA-00C entry, implementation, or independent review.

## Command outcomes

| Check | Method | Result | Exit |
|---|---|---|---:|
| File inventory | `rg --files` for named controls/registers/matrix/package evidence | Records located | 0 |
| Controlling record identities | PowerShell `Get-Item` + `Get-FileHash -Algorithm SHA256` for Roadmap v1.7, GDODR, DCR-015, work package, PA-00B decisions/registers | Sizes and hashes recorded in DCR/manifest where material | 0 |
| Archive identities | Recursive `Get-ChildItem -File` filtered to package archives; `Get-FileHash` | cb639, 090, 584 found; identities in DCR | 0 |
| Status/conflict review | `Import-Csv` / `Get-Content` on status, conflict, G0 gap, S0-G0 records | Conflicting G0 claims and explicit S0-G0 not-passed state confirmed | 0 |
| Matrix structure | PowerShell `Import-Csv`; unique-ID/required-column check | 174 rows, 174 unique IDs, 16 required fields present | 0 |
| Matrix wording/locators against Catalog DOCX | Attempted .NET `IO.Compression.ZipFile` / `ZipArchive` extraction | Failed: compression types unavailable; exact text/locator not reproduced | 1 |
| Python fallback | `python -c ...` | WindowsApps Python executable failed to launch | no process exit code |
| Git state | `git status --short --branch` at root | Not a Git repository | 128 |
| Git version | `git --version` | git version 2.55.0.windows.5 | 0 |
| .NET | `dotnet --info` | Host 8.0.19 x64; no SDK | 0 |

Initial wrapper quoting errors occurred before shell execution and had no shell exit code. No files were changed by failed checks. No destructive/external command was run.

## Environment snapshot

Workspace: `D:\Molecule to Market\V.2`; OS version `10.0.26200.0`; Git 2.55.0.windows.5; .NET host 8.0.19 x64; SDK absent; Python/py launchers present but execution unavailable. CLR reports 4.0.30319.42000. PSVersionTable and timezone value were not reliably exposed by the wrapper; exact PowerShell version is unknown. Root has no Git metadata; repository was not initialized.

## Scope limits

Archive identities are verified, but conflicting authority records prevent declaring a controlling PA-00B package/member scope. Matrix row structure passes; exact text/locator comparison is not reproduced. Existing S0-G0 receipts are prior evidence, not independent review. No full workspace manifest audit or gate assessment was performed. Historical manifest anomalies remain untouched.

No scientific validity, regulatory compliance, independent assessment, gate passage, or PA-00C eligibility is claimed.
