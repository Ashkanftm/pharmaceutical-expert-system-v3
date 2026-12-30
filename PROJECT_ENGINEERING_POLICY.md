# Pharmaceutical Professor System V3 Engineering Policy

**Status: Mandatory repository policy**
**Scope: All project planning, implementation, verification, and acceptance work**
**Execution principle: Software Execution First — owner direction, 2026-12-30**

This policy governs engineering execution for Pharmaceutical Professor System V3. It applies to owners, contributors, and AI agents working in this repository. It supplements the project-specific Catalog authority, V3 boundary, and other instructions in the root [AGENTS.md](AGENTS.md); where both apply, follow both. This document is the single canonical copy of the engineering execution policy.

## 1. Software execution first

The primary objective of project work is to build, integrate, test, and improve the actual software. Documentation, traceability, governance records, and reports are supporting instruments. They must not become independent workstreams or prerequisites unless they protect a material engineering, scientific, security, operational, maintenance, or owner-authority need.

Use the practical execution loop:

**Identify the next authorized outcome → Implement → Test → Integrate → Verify → Record only what matters → Continue.**

Do not create a document, register, report, approval step, or meeting solely because a workflow template or historical practice expects one. Do not duplicate information already available in an authoritative source, an existing work-package record, source code, schema, test, CI result, or other inspectable evidence.

A missing standalone document is not a blocker when the required information is already clear, authoritative, current, and inspectable elsewhere. A work package must not be held solely for nonessential documentation, formatting, administrative sign-off, or a duplicate evidence artifact.

## 2. Authority and engineering relationships

The governing authority hierarchy remains unchanged:

- **Project Catalog v1.0 / D03:** requirements and intended identity/behavior of the Professor.
- **D02 rev15.13:** architecture and technical direction.
- **D04:** its owner-established architecture/component-responsibility status.
- **Adopted Main Execution Plan rev1.1:** phase, work-package, task, and release sequence.
- **Owner decisions:** authorized scope and decision changes within their stated boundaries.
- **AGENTS.md:** repository-specific agent instructions and product boundary.

The logical engineering relationship remains:

**Decision → Architecture → Technical Specification → Work Package/Task → Execution → Evidence → Verification.**

This is a relationship between engineering concerns, not a mandatory seven-document production sequence. Satisfy each applicable link by referencing the existing authoritative source or by using the smallest practical record. Do not create a separate artifact for each link.

Work Packages remain the primary execution and reporting units. Preserve the adopted 22 phases, existing WP identities, Subplans, sequence, and accepted Catalog traceability. Do not create a parallel programme or replacement WP structure.

Before implementation, confirm that the work belongs to an existing authorized WP/task and that its actual prerequisites are satisfied. This may be established from the existing plan/WP and a concise task or pull-request description. A separate change proposal is required only for a material scope, sequence, architecture, security, scientific-method, data-contract, or owner-authority change. Routine implementation choices do not require new decision paperwork.

## 3. Proportionate design and documentation

Create or update documentation only when it materially helps implement, integrate, verify, operate, secure, or maintain the software, or when it records a consequential owner decision.

Apply these rules:

- **Requirements and traceability:** preserve the accepted Catalog v1.0 clause identities and existing traceability depth. Reference existing mappings; do not repeat or reopen accepted semantic-traceability work merely to populate another register.
- **Architecture:** retain decisions and contracts that define real component responsibilities, dependency direction, security boundaries, interfaces, state transitions, or integration behavior. Do not restate them in duplicate documents.
- **Technical specifications:** write or update a specification when an unresolved interface, data model, state model, algorithm, safety property, or operational behavior cannot be implemented safely from existing authoritative contracts. Keep it implementation-ready and limited to the affected behavior.
- **Routine code decisions:** encode ordinary implementation choices in clear code, types, schemas, tests, and focused pull-request context. Do not create a decision record for every function or refactor.
- **Execution evidence:** prefer executable tests, static checks, schema/migration validation, CI results, reproducible runtime observations, and inspectable code. Do not write a report that merely repeats those outputs.
- **Status reporting:** update the existing WP/task status where useful. Do not create a new tracker or per-task report if the existing source already gives an accurate status and evidence link.
- **Historical material:** preserve immutable owner-approved sources and historical evidence. Do not spend implementation time reconstructing historical rationale unless it resolves a current ambiguity or material risk.

If a proposed document or process step has no clear effect on implementation correctness, integration compatibility, safety/security, verification, operation, maintenance, or a required owner decision, remove it from the active execution path or defer it. Do not silently delete controlled source documents or frozen evidence.

## 4. Verification, acceptance, and status

Acceptance is based on observable software behavior and applicable technical requirements, not document volume.

Keep these states distinct:

- **Planned:** authorized for future work; not yet performed.
- **Performed:** work or a check was attempted; this alone does not mean it succeeded.
- **Completed:** the specified work is finished; this alone does not mean it was verified.
- **Verified:** applicable acceptance criteria were checked and passed, with identifiable evidence.
- **Accepted:** the authorized acceptance decision was made after the required evidence was available.

Never describe work as verified or accepted without the corresponding evidence and authority. Record failures, partial results, limitations, and unverified items accurately. Documentation, design, implementation, demonstrated capability, verification, and acceptance are separate claims.

Use primary evidence assessment: inspect the authoritative requirement and underlying evidence directly; evaluate relevance, completeness, consistency, and sufficiency; record material rationale and gaps; assign an accurate status; and perform applicable integrity checks. Do not claim independent review when none occurred. Independent reviewer assignment, independent sign-off, reviewer-availability waits, and independent-review artifacts are not mandatory project gates.

Substantive architecture assessment, design verification/validation, scientific and technical checks, test execution, security/privacy/data-integrity checks, clinical-scope and safety checks, and required acceptance evidence remain in force. Removing administrative gates does not waive engineering requirements.

## 5. Non-negotiable engineering safeguards

Software Execution First does not mean implementation without adequate design or verification. The following remain mandatory wherever applicable:

- Correctness against Catalog v1.0 and approved architecture/technical contracts.
- Clear component boundaries and compatible interfaces.
- Security, authentication/authorization, privacy, and protected-data handling.
- Scientific integrity, provenance, uncertainty, missing/conflicting/stale data handling, and reproducibility.
- Persistence integrity, transaction behavior, migrations, concurrency, recovery, and audit semantics where required.
- Synthetic fixtures for development, demonstrations, tests, benchmarks, and non-production evaluation.
- Separation of patient-specific information from synthetic data and general scientific knowledge.
- No real patient-data processing or clinical recommendation execution until the relevant technical safeguards and evidence are reconciled, implemented, and verified.
- Honest limitations and fail-closed behavior for capabilities whose prerequisites are not implemented.

External legal, licensing, regulatory, ethical, institutional, and professional-governance determinations remain outside software adjudication and must not be converted into system workflows or automated authorization decisions.

A prerequisite may block only the work that actually depends on it. Do not block independent scientific-source ingestion or unrelated engineering work because patient-data readiness or another separate capability remains incomplete.

## 6. Historical completeness and progress

Historical documentation completeness is not an objective requiring 100% completion. A 95% target may be used only for noncritical historical traceability or documentation completeness. It cannot excuse missing current engineering specifications, unresolved material decisions, unplanned implementation, missing verification, or critical security, data-integrity, recovery, scientific, or architecture defects.

Prioritize the next real engineering outcome in the adopted sequence. When a phase or WP is partially complete, continue with its actionable, unblocked work rather than generating another general status package. Keep blocked items explicit, identify the exact dependency, and continue work that does not depend on that blocker.

## 7. Scope and enforcement limits

This policy governs repository engineering execution. It does not change the approved V3 product boundary, requirements baseline, architecture baseline, or adopted 22-phase sequence.

Repository files alone cannot technically force every external AI model or tool to read or obey them. Any agent launcher, Supervisor, or IDE integration that enforces repository instructions must preload root `AGENTS.md` and this policy. Changes to such runtime integrations require their own authorized implementation work.

## References

- Repository agent entry point: [AGENTS.md](AGENTS.md)
- Project overview and operating entry point: [README.md](README.md)
- Project decisions: [docs/DECISIONS.md](docs/DECISIONS.md)
- Adopted execution plan: [owner adoption record](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md)
