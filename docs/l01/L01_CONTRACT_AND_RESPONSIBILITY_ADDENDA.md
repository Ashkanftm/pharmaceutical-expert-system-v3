# L01 contract and responsibility addenda

**Status:** successor design placeholder; not D04 approval and not implementation evidence.

## D04 v1.1 inventory

The DOCX was extracted directly from `word/document.xml`. Section 4.3 enumerates A-01 Request & Interaction Gateway; A-02 User Workbench & Result Renderer; A-03 Domain Capability Registry; A-04 Task Planner & Decomposer; A-05 Model/Tool Router & Execution Scheduler; A-06 Source, Document & Retrieval Services; A-07 Evidence Qualification Service; A-08 Claim-Evidence Graph & Assessment Service; A-09 Scientific Reasoning & Synthesis Service; A-10 Experiment, Observation & Failure Service; A-11 Artifact & Project Memory Service; A-12 Policy, Identity & Authorization Service; A-13 Decision & Change-Control Service; A-14 Evaluation, Observability & Quality Service; A-15 Audit, Provenance & Reproducibility Service; A-16 Pharmaceutical Lifecycle Capability Pack; A-17 Verification & Validation Harness.

Section 4.4 explicitly enumerates nine contracts: Task Intake, Plan, Authorization Decision, Tool Invocation, Source Ingestion, Evidence Qualification, Claim Assessment, Artifact Publication, and Change / Event. The DOCX does not provide an unambiguous ten-item invariant list. It contains an epistemic invariant and other proposed data/integrity invariants; no count of ten is asserted.

## Responsibility rules

| Entity/operation | Accountable owner | Producer to consumer | Status |
|---|---|---|---|
| Request identity/context | A-01 | User to A-04/A-12 | D04 Task Intake context |
| Plan DAG/stop conditions | A-04 | A-01/A-03 to A-05 | D04 Plan context |
| Authorization decision | A-12 | Plan to execution boundary | D04 Authorization context |
| Invocation/retry | A-05 | A-04/A-12 to adapter | D04 Tool Invocation context |
| Raw source/version | A-06 | Source adapter to A-07 | D04 Source Ingestion context |
| Evidence qualification | A-07 | A-06 to A-08/A-09 | D04 Evidence Qualification context |
| Claim/assessment version | A-08 | A-07/A-09 to A-09/A-11 | D04 Claim Assessment context |
| Scientific argument/draft | A-09 | Evidence/claims to A-02/A-11 | Component responsibility only |
| Artifact/project version | A-11 | A-09/A-14/A-17 to A-02 | D04 Artifact Publication context |
| Material append-only event | A-15 | Owning service to audit store | Producer mapping unresolved |
| Evaluation result | A-14/A-17 by distinct operation | Runtime/evaluation to artifact | Ownership split unresolved |

## Successor contracts

No L01 addendum is accepted because clause semantics have not been decomposed. Candidate families for clause-specific specification: request context, evidence reference, assessment, capability maturity, action proposal, resource budget, feedback/outcome, change proposal, failure event. Required version, fields, validation, ownership, state transitions, idempotency, concurrency, bounded retries, errors and observability remain OPEN. A universal envelope/state machine is not a substitute.

## Professor identity and authority

Teaching, consulting/problem solving, and research/reporting are objective-specific modes of one Professor identity. Scientific autonomy supports ideation, critique and revision; it grants no execution or protected-change authority. Evidence, provenance, uncertainty and conflicting claims remain distinct and retained. No complete-expertise claim without evidence.

## D04 relation and unresolved blockers

The nine named contracts are D04 context only; new schemas and behaviors must be labeled L01 successor refinements. Shared A-08/A-09/A-11 responsibilities risk duplicate assessment, synthesis and artifact state. Assign one owner per entity before acceptance. AT refs require exact matching against Document 02 rev15.11. Rev15.11's 127 reassessments remain NOT APPROVED—EVIDENCE INSUFFICIENT. Catalog mentions real-world clinical/regulatory activities; preserve educational domain knowledge but exclude clinical recommendations/validation and external governance workflows under the V3 boundary.
