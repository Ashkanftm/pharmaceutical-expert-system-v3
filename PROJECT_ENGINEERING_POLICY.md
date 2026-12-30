# Pharmaceutical Professor System V3 Engineering Policy

**Status: Mandatory repository policy**
**Scope: All project planning, implementation, verification, and acceptance work**

This policy governs engineering execution for Pharmaceutical Professor System V3. It applies to owners, contributors, and AI agents working in this repository. It supplements the project-specific Catalog authority, V3 boundary, and other instructions in the root [AGENTS.md](AGENTS.md); where both apply, follow both. This document is the single canonical copy of the engineering execution policy.

## Non-negotiable execution

Engineering execution is required and cannot be waived by a generic 95% completion target. Only the user may waive a specific engineering requirement, and the waiver must name the exact requirement and its scope. Never infer a waiver from a target, deadline, status, or silence.

Use this execution loop:

**Understand the task -> Implement -> Test -> Integrate -> Verify -> Record only material outcomes -> Continue**

Use the existing decision, architecture, specification, WP, and source records as inputs; do not recreate them. Add or update a planning record only when the work changes an approved scope/sequence, resolves a material design ambiguity, or needs a durable handoff. A task already authorized by the adopted plan and sufficiently constrained by existing architecture/specifications does not need a new document-chain entry before implementation. Do not bypass an explicit source-defined technical prerequisite or make an architecture/scope change without the applicable authority.

The decision-to-verification relationship remains a way to find the governing source and prove a material outcome, not a mandatory sequence of separately authored documents. Record rationale only when needed to explain a material decision, risk, deviation, or unresolved issue.

## Evidence and traceability

Historical decision traceability and historical documentation completeness are not objectives requiring 100% completion. The 95% target may be used only for noncritical historical traceability and noncritical documentation completeness. It cannot excuse missing engineering specifications where needed, unverified implementation, or unresolved critical security, data-integrity, recovery, scientific-correctness, or architecture requirements.

Traceability must be sufficient to identify the governing requirement and inspect evidence for a material engineering outcome. Prefer existing source links, code, tests, schemas, migrations, CI results, runtime behavior, and concise commit/PR context. Do not create a parallel register, per-WP narrative, duplicated matrix, or standalone evidence report when the same fact is already directly discoverable. Record a status rationale and concrete gaps when making a material readiness/acceptance decision; do not turn routine implementation into a reporting exercise.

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
