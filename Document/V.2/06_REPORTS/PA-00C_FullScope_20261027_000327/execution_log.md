# Execution Log

| Command/attempt | Result | Exit/status |
|---|---|---:|
| Get-ChildItem and targeted rg | Workspace/source inventory | 0 |
| Combined source reads | Output truncated; focused reads followed | 0 truncated |
| git rev-parse root; git status | Not a repository | 128 each |
| git --version; dotnet --info | Git 2.55; .NET runtime present, no SDK | 0 |
| node version; npm.cmd --version | Node 24.21.0; npm 11.19.0 | 0 |
| npm and codex PowerShell shims | Execution policy blocked | blocked |
| py.exe -0p | OS could not access executable | failed |
| node codex.js --version | codex-cli 0.164.0 | 0 |
| Supervisor GET / and /openapi.json; /health | 404; 404; 200 status ok | respective HTTP |
| targeted harness rg | no matches | 1 |
| archive outer Get-FileHash | four copies inventoried | 0 |
| prior normalized member comparison and fresh ZIP hash pass | 22 members; 5 match, 17 differ; all 44 hashes matched | 0 |
| first current member hash retry without loading assembly | repeated type/null errors; output ignored | failed |
| retry after Add-Type compression assembly | all 44 member hashes matched | 0 |
| Get-Acl root | ACL read only; not effective protected rights | 0 |
| package generation and validation | See receipt | pending |

No historical records changed.
