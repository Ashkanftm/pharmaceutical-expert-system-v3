# Delegated Governance and Readiness Requirements

Record ID: GOVERNANCE-REQ-PA-FU-2026-10-23-01
Version: 1.0
Status: ESTABLISHED UNDER EXPLICIT OWNER DELEGATION; EVIDENCE/IMPLEMENTATION PENDING
Authority: PA-FU-04 owner delegation recorded in PA-FU-OWNER-DECISIONS-2026-10-23-01
Effective for: Project governance and readiness planning under current Roadmap v1.7
Change record: DCR-PA-FU-002

## 1. Canonical gate sequence and decision boundary

Use the established canonical sequence without renaming, omission, or automatic progression:

**S0-G0 → G0 → G1 → G2 → G3 → G4 → G5 → G6 → G7 → G8 → G9 → G10.**

S0-G0 is the system governance/readiness gate before project G0. G0-G10 retain the current definitions and ordering in 00_GOVERNANCE/roadmap/Gate_Definition_and_Ordering_Decision_Record_GDODR-2026-10-23_v1.0.md and the controlling Roadmap v1.7. Gate evidence and authorization are scope-bound; a completed work item never advances a gate by itself.

## 2. Authority and role separation requirements

For every gate and consequential work package, record named accountable roles and their delegated scope:

- **Project owner / authorized delegate:** sets or accepts project scope and risk disposition only within actual project authority.
- **Gate authority / acceptor:** records the explicit gate exit or hold decision for the exact scope and evidence.
- **Preparer / executor:** performs authorized work and preserves raw evidence.
- **Assessor / reviewer:** evaluates conformance and limitations. The assessor must not be the sole author/executor of the item being independently assessed.
- **Domain, security, privacy, data-rights, or other specialist reviewer:** assigned when the criterion or risk requires that competence.
- **Resource/data owner or administrator:** grants access controlled by that owner; project delegation cannot substitute for their permission.

Record any combined roles and the risk-based reason. Protected, high-impact, irreversible, or externally consequential work requires a qualified reviewer independent of the author/executor and the required separate approver. Do not claim legal, regulatory, clinical, institutional, or third-party authority from this project delegation.

## 3. Source and revision binding

Every gate package, evaluation, acceptance decision, and release decision must identify:

- exact source/artifact IDs, versions, repository or archive snapshot/revision, and SHA-256 hashes where available;
- the applicable requirement, clause, acceptance, and measurable-criterion IDs and counts;
- candidate/configuration/dependency/data/fixture identities that can affect results;
- the decision, change, and deviation records that define the scope;
- the controlled evidence location and evidence manifest/hash binding.

A changed source, candidate, fixture, threshold, or environment invalidates or limits the affected evidence; record impact and reassess the earliest affected gate. Preserve superseded evidence and decisions.

## 4. Readiness evidence requirements

### S0-G0 — system governance/readiness

Before project G0, the evidence package must include the current system charter and source-authority map; project/system scope boundary; authority/delegation and role-separation map; protected-resource and permissions map; change-control, stop, and escalation rules; evidence location and integrity method; security/privacy/data-rights assumptions; material system risks, conflicts, and dispositions. Record missing permissions as holds, not assumptions.

### G0 — exact project baseline

Bind the project to the exact controlling source versions/hashes and an actual repository or archive snapshot/revision; list requirement/clause IDs and counts where applicable; identify prior decisions, changes, known conflicts/gaps, evidence paths, and baseline custodian. A file inventory is not a repository revision. Resolve material source/hash conflicts or record an authorized, bounded hold before proceeding.

### G1-G10 — gate-specific readiness

Use each gate's entry, required evidence, exit, hold/rework conditions, and authority in the existing GDODR and current Roadmap. At every gate, record an explicit entry status and exit disposition, applicable/not-applicable criteria with rationale and authority, evidence references, deviations/limitations, assessor, acceptor, and authorization needed for the next action. Apply stronger independent review where risk or the controlling gate definition requires it.

No gate may be recorded as passed solely because its requirements have been written or its evidence package has been planned.

## 5. Evidence and status vocabulary

Keep separate fields for document-control status, work progress, assessment result, acceptance, authorization, and gate disposition. Use the following meanings without promotion between them:

- Planned: intended work/evidence; not started.
- Attempted: started; completion not implied.
- Executed: action occurred and output was preserved.
- Verified: evidence demonstrates conformance to specified requirements/design.
- Validated: evidence supports fitness for stated intended use.
- Accepted: designated acceptor decided for the stated scope/evidence.
- Authorized: competent authority permitted the specific action/resource/scope.
- Gate passed/exited: named gate authority recorded exit against exact source-bound evidence.

A plan is not execution; execution is not verification; verification is not validation; acceptance is not authorization; none alone means a gate passed.

## 6. Requirements status and limits

These governance/readiness requirements are established under the owner's explicit delegation. This record does not implement controls, supply missing evidence, appoint actual people, grant external permissions, or record any gate exit. S0-G0 and G0 remain NOT PASSED until their own evidence and authorized dispositions are recorded. No legal/regulatory status or authority is asserted.
