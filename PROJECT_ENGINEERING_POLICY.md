# Pharmaceutical Professor System V3 Engineering Policy

**Status:** Mandatory repository policy  
**Execution principle:** Software Execution First — owner direction, 2026-12-30

## 1. Primary objective

Build, integrate, test, and improve the software. Documentation, traceability, reports, and process controls support engineering; they are not independent deliverables or execution gates by default.

Use this loop:

**Identify the next authorized outcome → Implement → Test → Integrate → Verify → Record only what matters → Continue.**

Do not create a document, register, report, approval step, or meeting solely because a template or historical practice expects one. Missing standalone documentation is not a blocker when the required information is clear in an authoritative source or inspectable in code, schemas, tests, CI, or runtime evidence.

## 2. Authority and work structure

Apply the existing authority hierarchy without changing project scope or sequence:

- **Catalog v1.0 / D03:** requirements and intended identity/behavior of the Professor.
- **D02 rev15.13:** architecture and technical direction.
- **D04 rev15.13:** owner-approved by the explicit 2026-11-07 decision; preserve the historical pending-approval wording in its immutable source carrier and verification JSON.
- **Main Execution Plan rev1.1:** controlling 22-phase and WP/task sequence.
- **Owner decisions and AGENTS.md:** authorized scope changes and repository/product boundaries.

Work Packages remain the primary execution units. Preserve the 22 phases, existing WP identities, Subplans, dependencies, and accepted Catalog traceability.

The relationship **Decision → Architecture → Specification → WP/Task → Execution → Evidence → Verification** remains mandatory as an engineering relationship, not as a seven-document production sequence. Reference existing authoritative material; do not copy it into duplicate registers.

Before work, confirm the existing authorized WP/task and its actual prerequisites. A concise task or pull-request description is sufficient for routine work. Create or update a separate decision/specification only for a material architecture, interface, data/state, security, scientific-method, scope, or sequence decision. Do not record routine function-level implementation choices as governance decisions.

Do not reopen accepted semantic traceability or create a competing Catalog/WP register.

## 3. Documentation and evidence

Apply a strict direct-impact test before creating or retaining any document. A document is justified only when it directly changes or protects Professor behavior, scientific correctness, security/privacy, data integrity/provenance, component compatibility, verification of a critical behavior, or reliable operation/maintenance. A consequential owner decision that changes one of these areas is also justified. If no direct causal link to one of those outcomes can be stated, do not create the document; remove existing redundant or superseded copies rather than archiving them.

Prefer executable evidence: code, types, schemas, migrations, tests, static checks, CI results, reproducible runtime observations, and inspectable artifacts. Do not write reports that merely repeat those outputs. Do not create standalone status reports, registers, matrices, audit narratives, meeting records, or traceability packages for administrative completeness. Update an existing technical contract only when implementation or verification would otherwise be ambiguous or unsafe. Preserve canonical approved source documents and the minimum technical contracts needed to build the Professor correctly. Historical evidence may be retained only where it establishes an active source authority, owner decision, unresolved technical dependency, or accepted architecture that still constrains implementation; otherwise remove it.

Keep these states distinct:

- **Planned:** authorized for future work.
- **Performed:** attempted; success not established.
- **Completed:** specified work finished; verification not implied.
- **Verified:** applicable criteria passed with identifiable evidence.
- **Accepted:** authorized acceptance decision made.

Use primary evidence assessment: inspect the requirement and underlying evidence, assess relevance/completeness/consistency, record material gaps and rationale, and state the accurate status. Independent reviewer assignment, sign-off, availability waits, and independent-review artifacts are not mandatory gates. Substantive architecture assessment, scientific/technical verification, security/privacy checks, testing, and required acceptance evidence remain mandatory.

## 4. Non-negotiable safeguards

Execution-first does not mean implementation without adequate design or verification. Preserve applicable correctness, component-boundary, security, authentication/authorization, privacy, scientific-integrity, provenance, uncertainty, data-integrity, persistence, transaction, migration, audit, recovery, and reproducibility controls.

Synthetic data remains mandatory for development fixtures, demonstrations, tests, benchmarks, and other non-production evaluations. Patient-specific information must remain separate from synthetic data and general scientific knowledge. The owner-approved clinical scope does not itself establish readiness: do not enable real patient-data processing or clinical recommendation execution until the relevant safeguards and evidence are implemented and verified, including qualified-professional review. External legal, licensing, regulatory, ethical, and professional-governance determinations remain outside software adjudication.

A prerequisite blocks only work that actually depends on it. Do not block independent scientific-source ingestion or unrelated engineering because patient-data readiness or another separate capability remains incomplete.

## 5. Progress and enforcement

Prioritize the next real engineering outcome in the adopted sequence. Continue unblocked work when another task is blocked; identify the exact dependency rather than pausing an entire phase. The 95% target may apply only to noncritical historical traceability/document completeness; it cannot excuse missing current specifications, unplanned implementation, missing verification, or critical technical risks.

This policy governs repository work but cannot force external tools to obey it. Agent launchers or IDE integrations must preload AGENTS.md and this policy if runtime enforcement is required.
