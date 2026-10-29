# WP-00 environment inventory

Read-only inventory of `D:Molecule to MarketV.2`; no project scripts, package installs, test commands, credential reads, or `.env` content reads.

## Repository and runtime
- Workspace root `.git` absent. `git rev-parse --show-toplevel` and `git status --short` report not a repository (128). A `.git` exists inside historical `09_SNAPSHOT_PA-00B-010`; it is excluded and is not evidence for root status. Root Git initialization was not performed: no clean source revision is evidenced and initialization would alter protected control state without establishing a source baseline.
- Git: `2.55.0.windows.5`. Node: `v24.21.0`.
- Python and `py` launcher commands found but could not launch (“file cannot be accessed by the system”). npm and Codex PowerShell shims blocked by execution policy; versions unavailable.
- Windows PowerShell workspace. OS caption/version query denied by WMI access boundary. PowerShell host version not captured. Workspace files readable and report folder writable; ACLs not queried or altered.

## Dependencies and tests
No root application dependency manifest, lockfile, test harness configuration, or test command found in nonhistorical workspace files. Eligible files are documentary records plus one PowerShell tool artifact. No project scripts executed.

Planned only: pin exact dependency versions and lock transitive dependencies; record licenses/provenance and vulnerability evidence in an authorized environment. After an application source and runtime are authorized, establish deterministic unit/contract tests with clearly labeled simulated fixtures and requirement-to-test traceability. No dependency installed and no test run.

## Source snapshot and limitations
`wp00_source_snapshot_manifest.csv` records relative paths, byte sizes and SHA-256 for eligible files. It excludes `.git`, `node_modules`, historical `08_ARCHIVE*` and `09_SNAPSHOT_PA-00B-010`, `.env`, caches, generated outputs, `dist`, `build`, and `__pycache__`. No secret contents were read or recorded.

Canonical matrix v1.6 SHA-256 recomputed as `f313333149ef47825590c65f89809bd04c0b7dc66be2988f3ce042d752a6767e`; 174 rows and 174 unique IDs. No WP-00 acceptance or S0-G0 pass is claimed; repository, runtime, and test baseline remain incomplete.
