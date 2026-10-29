# Gate Definition and Ordering Decision Record

Record ID: GDODR-2026-10-23-01  
Version: 1.0  
Status: Effective delegated governance decision; Roadmap v1.7 consolidation is proposed  
Decision date: 2026-10-23  
Decision authority: Codex, exercising the project owner's explicit delegation in the current task  
Owner approval context: APR-DOC05-2026-10-23-01  
Source baseline: Roadmap v1.5 SHA-256 `a1ece77e772dccd4fe84299b045a8bf383d831caa26a9f7bc42cd7e50f4d6592`; approved Roadmap v1.6 SHA-256 `267af6a15b78f5c4a258cb7405bb373ce91a5ef54227a020f7ef245909e1cf0f`

## Decision and source interpretation

Roadmap v1.5 explicitly orders and conditions project gates G0-G8. Project history and architecture/control text require evidence-based gates, clear authority boundaries, a cross-cutting integrity and governance plane, and no automatic progression. The inspected source set does not define G9, G10, or S0-G0. Definitions below are this delegated decision, not claims about wording already present in source.

Canonical order: **S0-G0 -> G0 -> G1 -> G2 -> G3 -> G4 -> G5 -> G6 -> G7 -> G8 -> G9 -> G10.**

S0-G0 is a system-level governance/readiness gate before project G0. It covers the shared governance plane and authorization environment; G0 establishes the project-specific source/repository baseline. Reassess S0-G0 after material changes to authority, protected boundaries, security/privacy controls, evidence infrastructure, or system-level assumptions. It is not a project work-package phase and does not replace G0.

The existing G0-G8 order and source conditions remain intact. Work packages may run concurrently where v1.5 permits (including WP-05 threat modeling alongside WP-01), but task progress does not imply a gate decision. G8's existing “owner-approved scope and release decision with regression evidence” means the bounded controlled-expansion scope and its regression decision. G9 is the distinct final decision to release the exact candidate into its operational setting. G8 does not implicitly authorize production deployment or external operation.

## Efficient risk-based control model

Use the same sequence with evidence proportional to risk. Routine, reversible, internal documentation or low-impact work may use delegated task authorization, a concise change record, relevant source/version evidence, and focused review. One traceable evidence item may support multiple criteria; avoid duplicate review paperwork.

Require explicit stronger review and authorization for high-impact or hard-to-reverse work; safety, privacy, security, or regulatory-sensitive work; protected controls/boundaries; production operation; data-rights changes; destructive actions; and external, clinical, laboratory, manufacturing, financial, or other real-world side effects. Use independent review where risk or policy requires it. An author or executor is not an independent reviewer of their own work.

No gate may be skipped silently. If a gate/criterion is inapplicable, record N/A, the reason, scope evidence, and authorized disposition. Hold or rework may be limited to affected scope. Rework returns to the earliest affected gate; preserve original results, deviations, and failures. A waiver must be explicit, scoped, reasoned, risk-accepted by the proper authority, and bounded by a review trigger. It cannot waive a protected rule or missing legal authority.

Keep these evidence/decision dimensions distinct:

- **Planned:** intended work/evidence; not started.
- **Attempted:** work started; completion is not implied.
- **Executed:** action occurred and output was preserved.
- **Verified:** evidence shows conformance to specified requirements/design.
- **Validated:** evidence supports fitness for the stated intended use.
- **Accepted:** designated acceptor recorded a decision for the stated scope/evidence.
- **Authorized:** competent authority granted permission for the specific action/resource/scope.

No state implies another. Document approval, evidence acceptance, or gate exit does not itself authorize implementation or external action. Preserve separate document-control, work-progress, and assessment-result fields. C0-C7 remain checklist-local and do not replace or rename G0-G10 or S0-G0.

## Canonical gate definitions

Each gate needs an explicit entry/exit disposition and retained evidence. The v1.5 G0-G8 sequence and stated stop conditions remain controlling.

### S0-G0 — System governance and readiness

- **Purpose:** Establish that shared governance, authority, access boundaries, and evidence controls can govern a project.
- **Entry:** A project/major initiative is proposed and its owner, intended scope, and system boundary are identified.
- **Required evidence:** Current charter/source-authority map; owner/delegate and relevant role separation; permission/protected-resource map; change-control and stop rules; evidence locations/integrity method; security/privacy/data-rights assumptions; material system risks and conflicts.
- **Authority/independence:** Owner or explicitly delegated system-governance authority decides. Independent security/privacy/domain review when risk requires; no system/model self-authorization.
- **Exit:** Authorities and controls are recorded; required permissions exist or remaining low-risk controls are explicitly bounded; material blockers resolved or held.
- **Hold/rework:** Unclear authority/access, unknown protected boundaries, missing human oversight, material unresolved risk, or unusable evidence controls.
- **Relationship:** Mandatory before G0. Reassess only on material system-level triggers; does not repeat G0's project baseline.

### G0 — Project source and repository baseline

- **Purpose:** Establish the exact project starting point.
- **Entry:** S0-G0 exited; project scope, source boundary, and task authorization recorded.
- **Required evidence:** Controlling source versions/hashes; requirement/clause IDs and counts where relevant; actual repository/archive snapshot and revision; prior decisions; conflicts/gaps; evidence paths.
- **Authority/independence:** Project lead/delegated baseline custodian prepares; second-person check for material hash/source/repository conflicts as risk requires; owner resolves authority conflicts.
- **Exit:** Reproducible baseline recorded; conflicts resolved or bounded by authorized disposition.
- **Hold/rework:** Missing controlling source, unexplained version conflict, required repository snapshot absent, or unreliable baseline.
- **Relationship:** After S0-G0, before G1; material source/repository changes return affected scope to G0.

### G1 — Authority and control

- **Purpose:** Define who may decide, access, change, review, accept, and authorize affected resources/actions.
- **Entry:** G0 exited for scope.
- **Required evidence:** Delegation/decision record; task scope and permitted files/resources; permissions/protected boundaries; audit/denial behavior; role separation; risk/threat assessment; change-control and rollback requirements.
- **Authority/independence:** Owner/delegate assigns roles and grants; security/control owner reviews protected boundaries; implementers/models cannot grant themselves authority.
- **Exit:** Required authority, access, audit, and denial contracts are documented and, when implementation is in scope, checked. Routine reversible documentation may use bounded task authorization.
- **Hold/rework:** Unknown permissions, privilege escalation, self-authorization, unreviewed protected write paths, or missing task authorization.
- **Relationship:** After G0; enables G2 and controlled work. Revisit material authority/security-boundary changes. WP-05 may proceed concurrently only where independent of unfinished controls.

### G2 — Scientific data integrity

- **Purpose:** Preserve source identity, provenance, meaning, and evidence status through data/knowledge workflows.
- **Entry:** G1 authority and data-access rules defined.
- **Required evidence:** Source/version/provenance and data-rights model; evidence/status semantics; schema/migration plan if applicable; lineage, no-auto-promotion, referential-integrity and contradiction-handling controls/checks.
- **Authority/independence:** Data/architecture owner decides technical integrity; qualified domain reviewer resolves material scientific meaning; independence from implementation when risk requires.
- **Exit:** Scoped traceability/integrity criteria met with inspectable evidence; source records remain distinct from claims and assessments.
- **Hold/rework:** Lost lineage, silent contradiction deletion, score/confidence conflation, unapproved source use, or broken referential integrity.
- **Relationship:** After G1; prerequisite to G3-G5. Material schema/source changes return affected items to G2.

### G3 — Baseline retrieval and orchestration

- **Purpose:** Establish reproducible behavior before adaptive improvements.
- **Entry:** G1/G2 contracts for tested scope available.
- **Required evidence:** Versioned representative tasks/data; fixed method/thresholds; reproducible baseline results; deterministic routing evidence where specified; authorization preflight.
- **Authority/independence:** Evaluation owner approves method/disposition; evaluator independent of implementation reviews material quality/safety claims.
- **Exit:** Baseline is reproducible with limitations and failures explicit.
- **Hold/rework:** No versioned benchmark, absent authorization preflight, non-reproducible output, or invalid evaluation setup.
- **Relationship:** After G1/G2 contracts; comparison point for G4. Evaluation-method changes invalidate affected comparisons.

### G4 — Adaptive selection and provider extensibility

- **Purpose:** Show adaptive routing/provider changes preserve or improve task-class outcomes without loss of control/provenance.
- **Entry:** G3 baseline reproducible.
- **Required evidence:** Comparative task-class results; provider/interface and provenance checks; relevant quality, robustness, latency, cost results; regressions/failure analysis.
- **Authority/independence:** Technical owner proposes; independent evaluator reviews material comparative claims; data egress/provider authority separately granted.
- **Exit:** Predeclared criteria met without material quality, safety, lineage, or authorization regression; tradeoffs recorded.
- **Hold/rework:** Lineage corruption, cost masking quality failure, inadequate comparison, or unauthorized data transfer.
- **Relationship:** After G3; informs G5/candidate selection. Material provider/routing changes return to G4 and relevant G1/G2 controls.

### G5 — Capability pilots

- **Purpose:** Evaluate bounded end-to-end capabilities in their stated experimental/intended-use scope.
- **Entry:** Relevant G2 integrity and G3/G4 evidence exist; scope/authorization explicit.
- **Required evidence:** Expert-reviewed scenarios; source-linked outputs; uncertainty/contradiction reporting; results/failures; intended use, exclusions, and risk controls.
- **Authority/independence:** Project owner accepts pilot scope; domain expert reviews domain claims; independent evaluator for material safety/intended-use claims.
- **Exit:** Pilot criteria met and limits visible; pilot passage does not establish release fitness.
- **Hold/rework:** Unsupported certainty, missing traceability, material domain error, or scope creep.
- **Relationship:** Builds on G2-G4 and informs G7; does not replace G6 readiness or G9 authorization.

### G6 — Operational readiness

- **Purpose:** Establish required operational, security, recovery, and support controls for the stated environment.
- **Entry:** Operational scope/risk defined; G1 controls exist.
- **Required evidence:** Persistence and restore/recovery; access/secrets; monitoring/incident response; backup/rollback and support owners; dependency/configuration inventory; relevant negative/security checks and runbooks.
- **Authority/independence:** Operations/security owners approve their areas; independent review for high-risk, protected, production, or externally consequential operation.
- **Exit:** Required controls have current evidence for the exact target environment; support/rollback owners assigned.
- **Hold/rework:** Critical security/recovery defect, unknown permission, unowned incident path, or environment mismatch.
- **Relationship:** Required before G7 for operational features and before G9 release; material environment changes return to affected G6 criteria.

### G7 — Acceptance and release candidate

- **Purpose:** Decide whether the exact candidate meets approved acceptance criteria and may be considered for controlled expansion.
- **Entry:** Applicable G2-G6 evidence available; candidate identity and criteria fixed.
- **Required evidence:** Run-specific verification; intended-use validation where applicable; criteria outcomes; defects/residual risks; traceability; candidate manifest/hash; rollback/recovery plan.
- **Authority/independence:** Named authorized acceptor decides; independent evidence reviewer where risk/policy requires. Authors/executors do not claim independent review.
- **Exit:** Criteria met, or authorized conditional acceptance states limits/conditions/follow-up; exact candidate identified. Acceptance is distinct from release authorization.
- **Hold/rework:** Required criterion lacks evidence; disqualifying defect unresolved; manifest/rollback missing; acceptor lacks authority.
- **Relationship:** After applicable G2-G6 evidence and before G8; changed candidate/criteria require reassessment of affected evidence.

### G8 — Controlled expansion

- **Purpose:** Approve bounded scope expansion/staged rollout using regression evidence.
- **Entry:** G7 accepted exact candidate; expansion scope/exposure/stop conditions defined.
- **Required evidence:** Owner-approved scope; regression results; staged rollout/canary and monitoring where applicable; rollback triggers; updated risk and affected-user/data analysis.
- **Authority/independence:** Owner/delegated scope authority approves; independent review as risk dictates.
- **Exit:** Bounded expansion scope and regression disposition approved, or expansion held; no unreviewed scope change.
- **Hold/rework:** Failed regression, unclear scope, missing stop/rollback, or unapproved substantive scope change.
- **Relationship:** Preserves v1.5 condition. Its “release decision” is the controlled-expansion scope/regression decision; it feeds G9 and is not final operational-release authorization.

### G9 — Controlled release and operational-readiness decision

- **Purpose:** Final go/no-go to release the exact candidate into its stated operational setting.
- **Entry:** Applicable G7 acceptance, relevant validation, G6 readiness, and G8 scope/regression decisions recorded; N/A gates have documented authorized dispositions.
- **Required evidence:** Exact package identity/hashes; requirement/evidence traceability; verification and intended-use validation status; risk/issue dispositions; support/monitoring; rollback/recovery; release notes/change propagation; required legal, data-rights, security, domain, and owner authorizations.
- **Authority/independence:** Named release authority decides. Stronger explicit owner/security/domain authorization and independent review for high-impact, irreversible, safety/privacy/security/regulatory-sensitive, protected-control, production, or external-side-effect releases.
- **Exit:** Dated go/no-go binds exact candidate and operational scope, conditions/limits, and authorizer; no-go returns named items for rework.
- **Hold/rework:** Missing verification/validation, unaccepted material risk, absent support/rollback, hash mismatch, missing authorization, or blocking defect.
- **Relationship:** After G8; authorizes a release decision but does not assert that release was executed. Execution is separately recorded and remains within authorization.

### G10 — Post-release monitoring, maintenance, and lifecycle transition

- **Purpose:** Operate under change control, monitor outcomes, maintain support, and close/transfer ongoing obligations.
- **Entry:** G9-authorized release is executed, or controlled no-go/withdrawal explicitly assigns remaining obligations.
- **Required evidence:** Monitoring/incidents; maintenance/change history; current owner/support/review triggers; rollback/retirement; applicable retention/security/user obligations; transfer/decommission evidence at end of life.
- **Authority/independence:** Operations owner handles delegated routine maintenance; project owner accepts major lifecycle transitions; independent review follows incident severity/risk. High-risk changes require renewed explicit authorization.
- **Exit:** G10 remains open as a continuing obligation while service is active. Closure/transfer requires service state, retained records, open risks, support, and continuing obligations to have named dispositions and acceptance.
- **Hold/rework:** Unowned incidents, unsupported operation, material unresolved risk, missing retention/disposition, or unapproved change. Re-enter earlier affected gates for material changes under change control.
- **Relationship:** Follows G9 and spans operation, maintenance, retirement, or transfer; closes the lifecycle record, not its evidence history.

## Rationale, trade-offs, and limits

The order preserves source-backed G0-G8, places shared governance before project baseline, distinguishes staged expansion from final release, and closes with continuing obligations. Risk-proportionate delegation keeps reversible documentation work light while explicit stronger review remains for protected/consequential work. Reusable traceable evidence avoids redundant paperwork; separate statuses prevent plans, execution, verification, validation, acceptance, and authorization from being conflated.

This decision is not evidence that any gate passed or behavior was implemented. It does not grant blanket implementation, production, clinical, regulatory, or external-action authorization and makes no regulatory-compliance claim. Reassess after owner changes to scope, source authority, risk posture, governance plane, protected controls, or gate criteria. Do not substitute C0-C7.