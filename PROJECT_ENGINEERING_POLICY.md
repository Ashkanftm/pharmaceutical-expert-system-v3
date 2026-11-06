# Pharmaceutical Professor System V3 Engineering Policy

**Status: Mandatory repository policy**
**Scope: All project planning, implementation, verification, and acceptance work**

This policy governs engineering execution for Pharmaceutical Professor System V3. It applies to owners, contributors, and AI agents working in this repository. It supplements the project-specific Catalog authority, V3 boundary, and other instructions in the root [AGENTS.md](AGENTS.md); where both apply, follow both. This document is the single canonical copy of the engineering execution policy.

## Non-negotiable execution

Engineering execution is required and cannot be waived by a generic 95% completion target. Only the user may waive a specific engineering requirement, and the waiver must name the exact requirement and its scope. Never infer a waiver from a target, deadline, status, or silence.

Use this mandatory chain for engineering work:

**Decision -> Architecture -> Technical Specification -> Work Package/Task -> Execution -> Evidence -> Verification**

Maintain these links in project records so that each relevant finalized decision has a current status and an explicit downstream architectural disposition; architecture is translated into implementation-ready technical specifications; specifications map to work packages and executable tasks; and actual work, outcomes, evidence, and verification are recorded. Do not begin unplanned implementation work: first place it in the chain, or record and approve a narrowly scoped change to the plan before execution.

The chain does not require exhaustive reconstruction of historical rationale. Record rationale when it is needed to resolve an active ambiguity, explain a material risk, or make a decision actionable.

## Historical and execution traceability

Historical decision traceability and historical documentation completeness are not objectives requiring 100% completion. The 95% target may be used only for noncritical historical traceability and noncritical documentation completeness. It cannot excuse missing engineering specifications, orphaned decisions, unplanned implementation, unrecorded execution, missing verification, or unresolved critical security, data-integrity, recovery, or architecture requirements.

Execution traceability is mandatory: current decision status and disposition, implementation-ready specifications, task mapping, work performed, outcomes, evidence, and verification must be recorded for all in-scope engineering requirements. Historical records may be incomplete if that does not leave a current decision ambiguous, a required disposition missing, or an active technical risk unresolved.

## Status and acceptance rules

Keep these states distinct in plans, reports, and acceptance records:

- **Planned:** defined and authorized for future work; not yet performed.
- **Performed:** work or a check was attempted; this alone does not mean it succeeded.
- **Completed:** the specified work is finished; this alone does not mean it was verified.
- **Verified:** the stated acceptance criteria were checked and passed, with identifiable evidence recorded.

Never describe work as verified without evidence. Record failures, partial results, and unverified items accurately. Documentation, design, implementation, demonstrated capability, and acceptance are separate claims; evidence for one does not establish another. Acceptance requires the applicable planned criteria, execution results, and verification evidence.

## Scope and enforcement limits

This policy governs repository engineering records and execution. It does not change the approved V3 product boundary or authorize a change in architecture, security controls, or project direction. Apply the current Catalog and project boundary instructions alongside this policy.

Repository files alone cannot technically force every external AI model or tool to read or obey them. For stronger enforcement, any agent launcher, Supervisor, or IDE integration must preload root `AGENTS.md` and this canonical policy and require acknowledgement before work. Such runtime integrations are outside this document and must be changed only through separately authorized work.

## References

- Repository agent entry point: [AGENTS.md](AGENTS.md)
- Project overview and operating entry point: [README.md](README.md)
- Project-specific Catalog and V3 boundary instructions: [AGENTS.md](AGENTS.md)
