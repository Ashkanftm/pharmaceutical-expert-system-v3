# Controlled Repository and Version-Control Requirements

Record ID: VERSION-CONTROL-REQ-PA-FU-2026-10-23-01
Version: 1.0
Status: REQUIREMENTS ESTABLISHED UNDER EXPLICIT OWNER DELEGATION; SETUP NOT AUTHORIZED
Authority: Owner version-control delegation recorded in PA-FU-OWNER-DECISIONS-2026-10-23-01
Change record: DCR-PA-FU-002

## 1. Required approach

Use a Git-compatible controlled repository as the project source-history mechanism. Keep the authoritative source tree and governance records under controlled access. The exact host and local/remote boundary must be selected in a separately authorized setup work package after data classification, access, backup, and administrator responsibilities are evidenced.

A private managed remote may be used only inside an approved hosting/data boundary with identity controls, protected branches, audit history, and recovery support. Public hosting is not an acceptable default. A working folder or dated ZIP collection alone is not the controlled history of record; it may be retained as an archive/evidence export.

A brief options comparison informed this requirement:

| Option | Fit | Limitation |
|---|---|---|
| Git-compatible repository | Provides revision identity, change history, branches, review, tags, and offline work; supports exact G0 baselines | Requires protected configuration, identity/access management, and separate backup/recovery. |
| Managed document library alone | Useful for approved documents and access controls | Does not provide an adequate source-code branch/merge workflow or a unified project revision identity. |
| ZIP/date-stamped folders alone | Simple immutable handoff snapshots | Weak concurrent change review and lineage; easy to lose the relationship between edits, approvals, and a release. |

The requirement is Git-compatible history plus controlled artifact storage as needed. This is not a selection or configuration of a specific product, host, or remote.

## 2. Versioned source and release artifacts

Version source, requirements, design, configuration templates, schemas/migrations, test/evaluation plans, fixture metadata, decision/change records, and release documentation needed to reproduce a controlled baseline. Bind large or restricted artifacts by immutable artifact ID, version, rights record, and hash in an approved evidence store. Keep secrets and data whose rights prohibit repository storage out of source history; record their controlled references and hashes where permitted.

Each release/baseline must bind a repository commit/revision, release identifier, exact artifact manifest, and SHA-256 values for released files. Use immutable release tags/identifiers; corrections create a new version and preserve the superseded record. Never rewrite accepted decision history.

## 3. Branch and change approval rules

- Protect the canonical main branch against direct pushes, force-pushes, and deletion.
- Make changes on attributable task branches and merge only through a recorded review/approval change.
- Require at least one qualified reviewer who did not author the change. Require separate owner/delegate or control-owner approval for governance authority, protected controls, acceptance criteria, and release-authority changes.
- Apply additional independent/domain/security/privacy review when risk or gate criteria require it.
- Require a reason, scope, affected artifacts, evidence, risk/impact, approval, and rollback/supersession path in each change record.
- Keep approvals, review comments, identities, timestamps, commit IDs, and release bindings in the audit trail. Do not silently amend or erase a recorded approval or decision.

## 4. Least privilege and protected governance records

Grant read access by default only as needed. Grant write, branch administration, approval, release, and repository-administration rights separately to named roles. Use individually attributable accounts, strong authentication, promptly remove stale access, and periodically review membership. Automation credentials must be scoped, stored outside source, and rotated under the approved secrets process.

Protect owner decisions, authority/delegation records, gate dispositions, acceptance/approval records, source-authority registers, change records, and historical evidence from unreviewed edits and deletion. Amend by a new linked record with a clear supersession relationship; retain the original bytes and history.

## 5. Audit, backup, recovery, retention, and restore verification

Maintain an attributable audit trail for commits, reviews, approvals, branch-protection and access changes, releases/tags, artifact-manifest generation, backup jobs, and restore events. Export audit records with releases where the repository service's retention is limited.

Back up repository objects and released artifacts to an independently administered failure domain, encrypted in transit and at rest, with restricted restore credentials. Version history is not a backup. Define a named backup owner, backup schedule, retention schedule, recovery objectives, and escalation path before operational adoption.

Retain project records through the active project and the longer of applicable contractual/legal retention requirements and the approved project schedule. Preserve superseded decisions and release evidence; do not destroy records under hold or without an authorized disposition. If the applicable retention period is unknown, preserve records and resolve it before disposal.

Verify recovery by restoring a representative repository and release artifact set before operational adoption and at least annually thereafter, and after a material backup/migration change. Verify commit/tag history, protected governance records, artifact hashes, audit records, and documented recovery time/results. Record failures and corrective actions; do not describe an unverified backup as recoverable.

## 6. Separate setup authorization

This requirements record does not initialize or configure a repository; create a remote; choose a provider; migrate files/history; install tooling; set branch protection; create accounts; change permissions; or run a restore exercise. Those actions require a separate bounded setup/change record, an approved source baseline, named administrators/reviewers, data-rights and hosting boundary, and specific execution authorization.
