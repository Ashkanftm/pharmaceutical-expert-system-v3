# Mandatory AI-Agent Instructions

## Mandatory first-session instruction

Before inspecting, planning, or modifying any project work, read the repository-root [PROJECT_ENGINEERING_POLICY.md](PROJECT_ENGINEERING_POLICY.md) and this file. Both are mandatory. This file remains the canonical project-specific instruction entry point; the policy is the canonical engineering execution policy.

## Project Catalog authority and alignment

The complete Project Catalog defines the intended identity, intellectual character, knowledge, reasoning, behaviours, capabilities, and principles of the Pharmaceutical Professor. It is not merely a feature list or optional reference.

Every plan, phase, work package, technical decision, implementation, and evaluation must be derived from and checked against the complete Catalog. The execution plan determines sequence; the Catalog determines what the Professor must become.

Before work, identify **V2 Project Catalog v1.0** as the sole controlling V3 requirements baseline, per the owner's explicit instruction, and record that authority in the active project records. The source carrier is `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`; its SHA-256 is `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`, verified against the repository file on 2026-11-05. Use the v1.0 carrier's clause IDs and content, preserve exact source references, and record discrepancies. Do not require, infer, or make claims about original Catalog v0.9 source bytes or equivalence. This authority authorizes requirements interpretation, design, planning, and traceability, not a specific implementation operation, implementation/verification/acceptance, or any change to separate V3 scope boundaries.

Use the complete Catalog as the product-definition authority. Preserve the owner-accepted Catalog baseline and existing semantic-traceability work; do not reopen, regenerate, or duplicate that work merely to satisfy a reporting format. For an active task, consult and reference only the Catalog obligations that materially constrain the behavior, boundary, or acceptance being implemented. Reuse an existing mapping or source reference where available. Create additional clause-level analysis only when a concrete ambiguity, implementation risk, or unmet source-defined gate requires it. Demonstrate realized capability through code and executable evidence, not through a new descriptive matrix.

## Main execution sequence authority

The owner-adopted **V3 Authoritative Main Execution Plan rev1.1 Comprehensive** is the single top-level authority for V3 sequencing and coordination across phases, tasks, work packages, implementation, evidence, verification, and release. Start from [the active plan](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx) and [its owner adoption and authority record](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md). Do not schedule from historical plans where they differ.

Precedence is subject-specific: V2 Project Catalog v1.0 / D03 controls requirements; D02 rev15.13 controls architecture and technical direction; D04 remains at the status its controlling record establishes, including the documented approval-state discrepancy; the adopted plan controls sequence only; this file controls the V3 product boundary. The plan cannot override source requirements, architecture, D04 status, or project boundaries, or invent technical decisions. Preserve explicit technical, design, and source-defined prerequisites that materially affect the task; they block only dependent work. The owner accepted the existing semantic-traceability depth on 2026-11-07: do not reopen or duplicate it. Missing duplicate paperwork, reviewer availability, or independent sign-off is not a blocker. Adoption asserts no implementation, runtime verification, scientific validation, regulatory compliance, acceptance, or project completion.

## Evidence and implementation discipline

Distinguish documentation, design, implementation, demonstrated capability, and acceptance evidence. Never claim capability from prose or file creation alone. Verify engineering correctness and realization of the Professor identity.

Inspect existing V3 work before rebuilding. Reuse, adapt, or replace existing work only with evidence and rationale; avoid duplicate work.

## V3 boundary

The owner-approved `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` expands V3 to patient-specific clinical decision support and real patient records, with qualified-professional review. Its controlled record and impact register are `docs/OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md` and `docs/OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md`. The prior non-clinical/synthetic-only/no-patient-data/no-recommendation restrictions are superseded within that scope. Synthetic data remains mandatory for demonstrations, development fixtures, automated tests, benchmarks, and other non-production evaluations. Patient data must remain distinct from synthetic data and general scientific knowledge.

The owner decision does not itself reconcile technical contracts or establish implemented, verified, scientifically validated, regulatory-compliant, or accepted capability. Until relevant security, privacy, storage, authorization, audit, retention, provenance, professional-review, and recovery contracts and evidence are reconciled, do not enable real patient-data processing or clinical recommendations. Technical integrity and security remain in scope. External legal, licensing, authority, and governance determinations must not become system workflows, fields, checks, gates, triggers, or automated decisions.

If Catalog requirements appear to conflict with existing V3 decisions or scope, surface the exact conflict and propose a traceable resolution. Do not silently weaken either.

## 92-domain registry succession (owner direction, 2026-12-02)

The owner-directed 92-domain registry is the current V3 supporting domain registry/inventory baseline; the historic 80-domain registry is superseded throughout the project. Apply this succession direction to active governance and future work. The exact authoritative 92-entry artifact has not yet been identified or verified: do not infer entries or claim migration complete. V2 Project Catalog v1.0 remains the controlling requirements baseline, and D02 rev15.13 remains architecture/technical direction; this direction supersedes only the supporting domain registry/inventory baseline and does not change Catalog or D02 source text or meaning. Preserve exact source quotations and historical/frozen evidence. See `docs/DECISIONS.md` entry `OWNER-DECISION-2026-12-02-DOMAIN-REGISTRY-SUCCESSION` and `docs/DOMAIN_REGISTRY_SUCCESSION_IMPACT_REGISTER_2026-12-02.md`.
## Owner-directed primary evidence assessment policy (2026-12-30)

`OWNER-DECISION-2026-12-30-PRIMARY-EVIDENCE-ASSESSMENT` in `docs/DECISIONS.md` removes independent reviewer assignment, independent sign-off, reviewer availability waits, and independent-review artifacts as mandatory project gates. Active V3 work uses primary evidence assessment with direct source/evidence inspection, documented rationale, gaps, status, traceability, and integrity checks. Substantive technical architecture review, verification, validation, tests, security/data-integrity checks, and acceptance evidence remain in force where required. Immutable adopted sources and frozen records remain unchanged; superseded independent-review wording in them is historical/source wording and is not an active operational gate.

The execution-first operational interpretation for the selected phases is maintained in `docs/WORK_PACKAGE_READINESS_2026-11-07.md`. Use its 16-phase table to guide bounded implementation and verification; it preserves the adopted plan's phase, step, WP/component identities, sequence and dependencies and does not replace or amend the plan.

