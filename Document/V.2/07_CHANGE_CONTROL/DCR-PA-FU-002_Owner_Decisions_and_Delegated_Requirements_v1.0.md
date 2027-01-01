# Document Change Record — Owner Decisions and Delegated Requirements

Record ID: DCR-PA-FU-002
Version: 1.0
Record type: Controlled document change record
Date: 2026-10-23
Status: IMPLEMENTED / CLOSED FOR DOCUMENTARY AND REQUIREMENT-SETTING SCOPE
Authority: Explicit owner decisions in current task, including delegation for PA-FU-04 and version-control requirements
Change-control basis: Existing DOC-07/DOC-09 and Roadmap revision/change-record conventions; D-08
Release: PA-FU-OWNER-DECISION-2026-10-23-01

## Purpose and prior status

Record the owner's five explicit instructions, finish the documentary work they authorize, and propagate current PA-FU status. The prior DCR-PA-FU-001 is closed only for its documentary scope. Its recorded results were PA-FU-01 PARTIALLY RESOLVED, PA-FU-02 BLOCKED, PA-FU-03 PARTIALLY RESOLVED, and PA-FU-04 PARTIALLY RESOLVED. This change supersedes those statuses only where the new evidence and decisions below update them. Prior records and manifests are preserved unchanged in 08_ARCHIVE/pre_owner_decision_release_2026-10-23/.

## Owner decisions and actions

1. **PA-FU-01:** Owner accepts all 14 rows in Owner Technical Decision Manifest v0.9. The exact row title and recommendation wording are copied from the source into Owner_Technical_Decision_Disposition_Register_v1.0.csv. ADR-TECH-005/007 acceptance is limited to the recommended approach inside their existing approved high-level requirement boundary. All 14 dispositions accept technical recommendations; none authorizes implementation, testing, procurement, deployment, or operation.
2. **PA-FU-02:** Owner requested a detailed explanation. PA-FU-02_evaluation_prerequisites_guide_v1.0.md explains the candidate identity, hashes, scope, environment, fixtures/data rights, numeric thresholds, evaluator/reviewer/acceptor, evidence and execution authorization. No test was run and no evaluation was authorized.
3. **PA-FU-03:** Owner says Catalog is context only and does not accept a version, approval status, or approval condition. A bounded workspace/library search found the v1.0 Catalog at 78,508 bytes and SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b. The referenced source member, source package member, selected derived package member, and standalone workspace file have matching Catalog hashes. No v0.8/v0.9 bytes were found. Current source registers contain differing status wording. The exact identity comparison is complete; historical semantic comparison and downstream traceability remain open.
4. **PA-FU-04:** Under explicit delegation, establish project governance/readiness requirements in Delegated_Governance_and_Readiness_Requirements_v1.0.md, preserving S0-G0 then G0-G10, exact source/revision binding, evidence, named gate authorities, independent assessor/approval role separation, and separate status fields. Requirements are established; people, permissions, evidence, and gate dispositions are not.
5. **Version control:** Under separate explicit delegation, establish Controlled_Repository_and_Version_Control_Requirements_v1.0.md for a Git-compatible controlled repository, versioned source artifacts, protected branch/change approval, auditability, least privilege, protected governance records, backup/recovery, retention, and restore verification. This does not authorize repository setup, tool installation, migration, host selection, or permission changes.

## Scope boundaries

No application feature, application test, scientific validation, Catalog semantic-equivalence determination, repository initialization/configuration/migration, gate assessment/pass, legal/regulatory authority, or independent review is claimed. Existing Roadmap v1.7 remains the sole current controlling Roadmap. PA-00A remains CLOSED / ACCEPTED for its earlier bounded scope.

## Affected current records

- PA-FU owner decision/delegation record v1.0 and 14-row technical disposition register v1.0
- PA-FU-02 prerequisites guide v1.0
- PA-FU-03 Catalog comparison report v1.0
- Delegated governance/readiness requirements v1.0
- Controlled repository/version-control requirements v1.0
- PA-FU resolution/evidence record v1.1
- PA-00A follow-up/version-control plan v1.2
- authority/version register; conflict/gap register
- execution ledger; README; PA-FU resolution report v1.1
- current AI report; canonical workspace artifact manifest
- PA-FU owner-decision release record v1.0

The prior versions, source manifest, PA-FU-001, decision request v1.0, previous current README/registers/ledger/report/manifest, and other historical artifacts remain preserved.

## Verification and disposition

Verification is limited to document/source identity, exact-text propagation, register consistency, status boundaries, file hashes/sizes, and manifest path/hash coverage. No application tests were run. Final check results and any failures are recorded in the current execution ledger and PA-FU report v1.1.

Disposition: closed for recording owner decisions, establishing delegated requirement sets, and completing the available Catalog identity comparison. PA-FU-02 remains BLOCKED; PA-FU-03 remains PARTIALLY RESOLVED; PA-FU-04 remains PARTIALLY RESOLVED because readiness evidence/gate dispositions are outstanding. Implementation readiness remains NOT ESTABLISHED.
