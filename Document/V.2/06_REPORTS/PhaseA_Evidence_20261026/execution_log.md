# Phase A execution log

| Command/action | Result / exit | Inputs and outputs |
|---|---:|---|
| `rg --files` targeted governance/archive/matrix searches | 0 | Files listed in session; no modifications |
| `Get-FileHash` both archives | 0 | 090: 508950 bytes, SHA-256 090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8; 584: 509997 bytes, SHA-256 584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72 |
| `git status --short --branch`; `git rev-parse --show-toplevel` | 128 | Root not a Git repository |
| `git --version` | 0 | 2.55.0.windows.5 |
| `python --version`; `py --version` | failed | launcher access denied by system |
| `node --version`; `npm.cmd --version` | 0 | v24.21.0; 11.19.0 |
| ZIP API attempt via .NET | failed | `System.IO.Compression.ZipFile` unavailable in runtime; no archive member report produced |
| `Import-Csv` matrix v1.6 | 0 | 174 rows, 174 unique IDs; all unresolved placeholders |
| npm PowerShell command | blocked | execution policy blocks npm.ps1; npm.cmd works |
| project build/tests/scripts | not run | out of scope, no verified application candidate/harness |

Created additive files: archive_identity.json; archive_members_both.json (failed empty evidence; unusable); inputs_hash_inventory.json; matrix_inventory.json; traceability_nine_id_comparison.json (matrix placeholder export only); G0_evidence_criterion_matrix.csv; GAP07_dataset_rights_assessment.csv; WP00_environment_inventory.md; PhaseA_Consolidated_Report_2026-10-26.md; this log; final_output_manifest.csv.

Not done: archive member-diff, successor ZIP, approved package claims, source paragraph export/comparison, similarity/merge, code changes, tests/builds, Git init/commit, dependency installs, ACL/security edits, gate register/PA-00A/PA-00B closure/matrix edits, secrets inspection, full source snapshot.
| Tool/runtime inspection | partial | `Get-Command py,python,python3,node,npm.cmd`; Python launches failed; Node/npm available |
| Read-only final output verification | 0 | Manifest compared path, size, SHA-256 for every file listed; all matched. Original archive hashes recomputed and match initial values. |
