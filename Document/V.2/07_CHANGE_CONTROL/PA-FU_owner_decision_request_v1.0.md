# PA-FU Owner Decision and Authorization Request

Record ID: DREQ-PA-FU-2026-10-23-01
Version: 1.0
Status: PREPARED - OWNER RESPONSE REQUIRED
Prepared under: DCR-PA-FU-001
Decision authority: Project owner
Current Roadmap: v1.7, sole current controlling Roadmap
Response status: No new owner decision is recorded in this request.

## Request 1 - PA-FU-01: individual technical decisions

The Owner Technical Decision Manifest v0.9 contains 14 rows. Its approval is approval of the decision-control artifact only.

- For ADR-TECH-001, 002, 003, 004, 006, 008, 009, 010, 011, 012, 013, and 014, record one owner disposition per row: accept the recommended default, amend it with exact wording, reject it with the selected alternative/requirement, or defer it with an owner and revisit trigger.
- ADR-TECH-005 and ADR-TECH-007 have approved high-level requirements. Decide whether to accept, amend, or defer each proposed implementation approach while preserving the already approved requirement boundary.
- Record each disposition in the controlled decision register and link any consequential change record. No row should be treated as approved until an exact disposition is recorded. Do not implement a choice solely because it appears as the recommendation in the manifest.

The manifest already contains the recommendation, alternatives, rationale, trade-offs, revisit triggers, and boundaries for each row. Those fields are the decision basis; this request does not propose substitute defaults.

## Request 2 - PA-FU-02: application evaluation authorization

Authorize a separate evaluation work package only after identifying:

1. The exact application candidate and source/configuration hashes to evaluate.
2. In-scope acceptance IDs and measurable criteria IDs from the approved v1.0 frameworks, intended-use boundary, environment, versioned task/fixture set, data rights, evaluator, required independent/domain review, and permitted test actions.
3. Numeric values and method for criteria that require predeclared thresholds, including retrieval thresholds for AC-10, workload/baseline/sample-window thresholds for AC-12, case-specific tolerances for AC-09, and quality floors/tolerances for AC-17/AC-18.
4. Whether any scientific-semantic or intended-use validation is separately authorized, with qualified reviewers and evidence requirements. Such validation is outside the current governance/baseline task.

The approved acceptance framework has 20 AC rows, each with Evidence_Status NOT VERIFIED. The measurable criteria register has 20 EV rows, each with Execution_status NOT RUN / NOT VERIFIED. Criterion approval is not a pass. This request does not declare any criterion passed.

## Request 3 - PA-FU-03: Catalog equivalence and downstream traceability

Authorize a separately scoped traceability work package and provide or designate:

1. The exact previously approved predecessor Catalog bytes/version/hash for comparison with the v2.2 Catalog reissue.
2. The controlling clause registry and required downstream mapping targets, including the applicable Document 02 and Document 04 baselines.
3. A comparison method and acceptance rules for structural and semantic differences, plus a qualified domain reviewer for semantic meaning.
4. Permission and data-rights boundary for the work, evidence location, reviewer independence needs, and authorized disposition authority.

The current register reports 174 clauses and says semantic equivalence was not independently re-proven. The workspace contains no downstream traceability artifacts. This request does not infer equivalence or authorize scientific validation under the current task.

## Request 4 - PA-FU-04: S0-G0/G0 evidence and repository baseline

Before any gate decision, designate the appropriate system and project authorities and provide/approve:

1. For S0-G0: current system charter/source-authority map; role and delegation separation; protected-resource and permission map; security/privacy/data-rights assumptions; material system risks; and required evidence/stop controls.
2. For G0: exact project scope and authorization; source/revision boundary; the repository or archive snapshot and revision identifier; requirement/clause IDs and counts; prior decisions; conflicts/gaps; and evidence paths.
3. The gate assessors/acceptors and any required independent review. A manifest is evidence of a file inventory and hashes; it is not by itself a repository revision or gate-exit decision.

Do not record S0-G0 or G0 as passed until the defined evidence has been assembled and the authorized gate disposition is recorded in the required order.

## Request 5 - version-control improvement assessment

The existing plan's improvement areas have been assessed under DCR-PA-FU-001. Before implementation, decide:

- Whether to establish repository history in this workspace, and the selected tool and local/remote boundary.
- Which files and archives form the initial baseline, who may write/review, and what protection/approval rules apply.
- Whether/how to use release identifiers, immutable artifact provenance, and a reproducible manifest generator.
- Who owns backup/recovery and what restore evidence is required.
- Exact authorization for any repository initialization or tooling/configuration change.

The assessment found no .git directory and no repository history. No version-control tooling was installed or configured by this task. D-08 remains controlling until a new exact owner decision is recorded.

## Decision recording

For each request, record the exact scope, selected option or deferment, rationale, approver, date, affected records, and any authorization boundary in the appropriate controlled decision/change record. Until then the corresponding item remains open or blocked as stated in the current follow-up plan.