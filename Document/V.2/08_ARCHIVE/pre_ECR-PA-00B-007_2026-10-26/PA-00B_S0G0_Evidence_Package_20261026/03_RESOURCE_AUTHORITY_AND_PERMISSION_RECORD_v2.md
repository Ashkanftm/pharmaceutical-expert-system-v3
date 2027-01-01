# Resource Authority and Permission Record

**Canonical record:** PA-00B S0-G0 package, 2026-10-26. **Scope:** bounded inspection only; no ACL or configuration changes.

Workspace D:\Molecule to Market\V.2 exists within allowed root D:\Molecule to Market; target exists. Get-Acl and icacls inspection succeeded for project and package. Parent/project ACL output shows inherited NT AUTHORITY\Authenticated Users Modify; project and target output also shows DESKTOP-02LJ9EP\CodexSandboxUsers Modify (inherited at target). This is an observed listing, not complete effective-access analysis or resource-owner grant. Resource owner and permission grantor remain unverified/unassigned.

Earlier error 267 was not reproduced when commands started from D: workspace root. A write/delete probe was blocked by execution policy and was not tested. No claim of tested write/delete permission is made. Package writes under task workspace authorization do not establish broader permission. No ACL change is justified by available evidence; no ACL/Supervisor setting changed.

| Resource/action | Evidence | Bounded status |
|---|---|---|
| Project/package existence and allowed root | Workspace context; literal-path inspection | Confirmed |
| ACL listing | Get-Acl and icacls returned successfully | Inspection succeeded; effective permissions/resource grant not fully established |
| Authenticated Users on parent | Inherited Modify shown | Observed; no recommendation to weaken controls |
| Codex sandbox group | Modify shown on project and inherited by target | Observed; not proof of separate owner grant |
| Error 267 | Did not recur from D: workspace root | Not reproduced |
| Write/delete probe | Execution policy blocked probe | Not tested |
| ACL/Supervisor changes | None | Not performed; no change justified |
