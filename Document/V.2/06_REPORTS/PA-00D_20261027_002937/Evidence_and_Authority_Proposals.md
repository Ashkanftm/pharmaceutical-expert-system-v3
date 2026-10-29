# Proposed evidence convention and authority matrix

**Status: TEMPLATE / PROPOSED - NOT ADOPTED.** Conforms in intent to delegated readiness requirements section 6 and GDODR evidence semantics.

## Evidence record convention

After adoption, use immutable IDs such as `EVD-<scope>-<UTC timestamp>-<sequence>`; do not recycle IDs. Store as `05_EVIDENCE/<scope>/<ID>/<descriptive-name>.<ext>` or a separately approved package path. Filenames carry ID, concise subject, version and date. Record SHA-256, byte size, media type, source/creator, acquisition/creation time with timezone, tool and version, host/environment identity, command/parameters, scope/baseline, permissions, transformations/redactions, custodian, related requirements/ECR/DCR, reviewer and review time. Capture execution logs with start/end timestamp, exit/result, stdout/stderr locations and all failed attempts. Retain failed/aborted artifacts and link corrections; never overwrite. Keep append-only manifest with ID/path/size/hash/status/provenance/relations; receipt lists verifier/tool/time and manifest hash. Re-read every entry and recompute size/hash. Hash proves identity only, not truth, completeness, rights, acceptance or authorization. Independent review records reviewer identity, independence/conflict declaration, scope, method, findings and disposition.

Controlled vocabulary fields remain separate: work state `planned / attempted / executed`; assessment `verified / validated`; decision `accepted`; permission `authorized`. These states are non-implicative; record the exact status with its object and authority.

## Evidence record template

`TEMPLATE - NOT EVIDENCE`: Evidence ID; title; version; status; creator/source; created/acquired at and timezone; scope/candidate; requirement IDs; method/tool/version/environment; command and exit; permission basis; provenance/transformation; file path; bytes; SHA-256; custodian; linked change/decision; reviewer/independence/conflict; findings; readback verifier/time; limitations; related failures/superseding items.

## Role and authority matrix

| Role | Owns/decides | Does not imply | Required record |
|---|---|---|---|
| Project owner/accountable delegate | Scope, resourcing, delegated project decisions | Access to third-party resources; protected-control change authority unless specifically delegated | Attributable scoped delegation/decision |
| Resource/data owner or rights holder | Resource ownership and permission within their authority | Project execution authorization or project acceptance | Resource-specific permission, purpose, handling, duration |
| Access administrator/custodian | Implements granted access under control policy | Authority to grant self-access or approve project scope | Access grant/denial and audit |
| Process/change authority | Authorizes specified process/change within delegation | Ownership of resource or protected control | Scope/action/candidate/environment/time/stop limits |
| Protected-control owner | Authority over named protected controls | General project authorization | Explicit control-specific decision |
| Preparer/executor | Produces and executes authorized work | Independent review, acceptance, self-authorization | Work/evidence log and conflict declaration |
| Independent assessor | Reviews evidence within competence | Execution authority, resource permission, final acceptance unless separately delegated | Independent review record and findings |
| Domain/security/privacy/data-rights specialist | Advises/reviews within expertise | Owner, access, execution or gate authority | Scoped specialist findings |
| Acceptor/gate authority | Accepts defined deliverable or makes gate disposition within authority | Permission, implementation authorization, another gate's passage | Separate attributable decision bound to evidence |
| Evidence custodian | Maintains controlled records and integrity receipts | Content approval or truth/acceptance | Custody and readback records |

No PA-00D individuals, appointments, permissions or authority grants are made by this proposal.
