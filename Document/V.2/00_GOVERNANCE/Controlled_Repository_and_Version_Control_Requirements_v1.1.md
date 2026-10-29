# Controlled Repository and Version-Control Requirements

Record ID: VERSION-CONTROL-REQ-PA-FU-2026-10-24-01  
Version: 1.1 (supersedes v1.0 for current requirements; v1.0 preserved)  
Status: APPROVED REQUIREMENT BASELINE UNDER EXPLICIT OWNER DELEGATION; SETUP NOT PERFORMED  
Authority: PA-FU delegated approval record v1.0  
Change record: DCR-PA-FU-003

## 1. Provenance and immutable baselines

Use a Git-compatible controlled repository as the authoritative source-history mechanism after a separately authorized setup package selects a hosting/local boundary. Every change must be attributable to a task/change record, author identity, timestamp, review, and approval. Bind each approved baseline and release to an immutable revision/commit ID, release ID, exact source/artifact manifest, and SHA-256 for every included file. Use immutable tags or equivalent protected release identifiers. Accepted baselines are not rewritten; corrections create a new version and preserve the previous record and approval lineage.

Record provenance for source, requirements, design, code, configuration, dependencies, generated outputs, data/fixtures, evaluation plans/results, decisions, and release evidence to the extent needed to reproduce and assess the scope. For restricted or large artifacts, bind controlled artifact ID/version, custodian, rights/access reference, and permitted hash without copying prohibited content into repository history. Record any unavailable provenance as a hold or bounded exception; do not infer origin.

## 2. Change approval and ECR/DCR use

Use an Engineering Change Record (ECR) for code, executable configuration, build/deployment configuration, schema, or operational-control changes. Use a Document Change Record (DCR) for controlled-document and governance-record changes. Where a change spans both, cross-reference both records and maintain one change scope/impact map. If no code/configuration changes, record ECR as not applicable with the basis; do not create a fictitious engineering change.

Each change record states reason, scope, affected IDs/versions, source and target hashes/revisions, risk/impact, verification/validation impact, data/security/privacy/rights impact as applicable, reviewer and required approver, execution authority, evidence, disposition, rollback or supersession path, and propagation checks. Require attributable review by a qualified person other than the author for protected or consequential changes. Governance authority, acceptance criteria, protected controls, access policy, and release-authority changes require separate approval by the owner/delegate or control owner with authority for that scope.

## 3. Protection, least privilege, and audit

Protect canonical main history from direct push, force-push, deletion, and unreviewed merge. Use task branches and recorded review/approval. Separate read, write, approval, release, and administration roles; grant least privilege to named identities; use strong authentication; remove stale access and review membership periodically. Keep secrets out of source and logs; automation credentials are scoped, protected, and rotated under an approved process.

Protect owner decisions, delegations, gate dispositions, acceptance/approval records, source-authority records, change records, and released evidence from unreviewed modification/deletion. Amend by linked new record; retain prior bytes. Preserve audit events for commits, reviews, approvals, access/policy changes, release tags, manifest generation, backup, and restore. Export audit records with a release where service retention is insufficient.

## 4. Manifest and hash controls

Every controlled release manifest records relative path/artifact ID, version, source/change record, byte size, SHA-256, and verification status. Before release, check that every required artifact has exactly one intended manifest entry, no required file is missing, no stale/unintended file is included, all declared sizes and hashes recompute, all cross-references resolve, and the release-manifest identity is bound by the release record. Handle the manifest's own hash explicitly outside the manifest or with a blank self-row to avoid circularity; never leave other entries unchecked.

Verify artifact hashes after copy/export and after restore. On mismatch, stop release/use, preserve the affected copy, identify the source of truth, and issue a documented correction or hold. The manifest is evidence of identity, not proof of semantic correctness or approval.

## 5. Backup, restore, and retention

Back up repository objects, releases, controlled evidence, and audit history to an independently administered failure domain; encrypt in transit and at rest and restrict restore credentials. Define named owners, schedule, retention, recovery objectives, escalation, and legal/contractual holds before operational adoption. Version history alone is not backup. Retain records through project life and the longer applicable legal/contractual period or approved project schedule. Where duration is unknown, preserve until an authorized retention disposition exists.

Before operational adoption, and at least annually and after material backup/migration changes, restore a representative repository and released artifact set. Verify commit/tag history, protected records, audit history, file counts, hashes, recovery time, and access controls. Record failures and corrective actions; do not label an untested backup recoverable.

## 6. Authorization boundary

This record establishes requirements only. It does not initialize/configure/migrate a repository, create a remote, select a provider, install tools, change permissions, set branch protections, create accounts, or execute backup/restore. Those actions require an approved source baseline, hosting/data boundary, named administrators and reviewers, ECR/DCR as applicable, and explicit bounded execution authorization.
