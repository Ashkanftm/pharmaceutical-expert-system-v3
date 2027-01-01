# Mandatory AI-Agent Instructions

## Mandatory first-session instruction

Before inspecting, planning, or modifying any project work, read the repository-root [PROJECT_ENGINEERING_POLICY.md](PROJECT_ENGINEERING_POLICY.md) and this file. Both are mandatory. This file remains the canonical project-specific instruction entry point; the policy is the canonical engineering execution policy.

## Project Catalog authority and alignment

The complete Project Catalog defines the intended identity, intellectual character, knowledge, reasoning, behaviours, capabilities, and principles of the Pharmaceutical Professor. It is not merely a feature list or optional reference.

Every plan, phase, work package, technical decision, implementation, and evaluation must remain consistent with the Catalog. For a concrete task, inspect only the Catalog obligations that materially constrain its behavior, boundary, or acceptance. The execution plan determines sequence; the Catalog determines what the Professor must become.

Before work, use the existing canonical reference to **V2 Project Catalog v1.0** as the sole controlling V3 requirements baseline. Do not create a separate authority record or repeat this fact in task documents. The source carrier is `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`; its SHA-256 is `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`, verified against the repository file on 2026-11-05. Use the v1.0 carrier's clause IDs and content, preserve exact source references, and record discrepancies. Do not require, infer, or make claims about original Catalog v0.9 source bytes or equivalence. This authority authorizes requirements interpretation, design, planning, and traceability, not a specific implementation operation, implementation/verification/acceptance, or any change to separate V3 scope boundaries.

Preserve the owner-accepted Catalog baseline and existing semantic-traceability work; do not reopen, regenerate, or duplicate that work merely to satisfy a reporting format. For an active task, consult only the Catalog obligations that materially constrain its behavior, boundary, or acceptance. Reuse an existing mapping or source reference where available. Add clause-level analysis only for a concrete ambiguity, implementation risk, or unmet source-defined gate. Demonstrate realized capability through code and executable evidence, not a new descriptive matrix.

## Main execution sequence authority

The owner-adopted **V3 Authoritative Main Execution Plan rev1.1 Comprehensive** is the single top-level authority for V3 sequencing and coordination across phases, tasks, work packages, implementation, evidence, verification, and release. Start from [the active plan](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx) and [its owner adoption and authority record](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md). Do not schedule from historical plans where they differ.

Precedence is subject-specific: V2 Project Catalog v1.0 / D03 controls requirements; D02 rev15.13 controls architecture and technical direction; D04 rev15.13 is owner-approved by the explicit 2026-11-07 confirmation in `docs/DECISIONS.md`. Its immutable source carrier and verification JSON retain historical pending-approval wording; preserve and explain that documentary discrepancy rather than rewriting the source. The 2026-11-06 Main Plan adoption record did not itself approve D04; the adopted plan controls sequence only; this file controls the V3 product boundary. The plan cannot override source requirements, architecture, D04 status, or project boundaries, or invent technical decisions. Unresolved technical, design, semantic, and approval gates block dependent implementation. No complete independent row-by-row semantic audit against all Catalog/D02/D04 obligations is established by plan adoption. Adoption asserts no implementation, runtime verification, scientific validation, regulatory compliance, acceptance, or project completion.

## Software Execution First (owner direction, 2026-12-30)

The primary objective is to build, integrate, test, and improve the software. Documentation, traceability, reports, and process controls support engineering; they are not independent deliverables or execution gates by default. Follow the canonical `PROJECT_ENGINEERING_POLICY.md`.

The Decision → Architecture → Specification → WP/Task → Execution → Evidence → Verification chain is a logical relationship, not a requirement to create seven separate documents. Reuse existing authoritative sources and executable evidence. Do not duplicate accepted Catalog traceability or create new registers/reports where current code, tests, schemas, CI, or WP records already provide the necessary information. Missing nonessential documentation must not block a WP. Preserve substantive architecture, security, scientific, privacy, provenance, data-integrity, recovery, clinical-scope, and acceptance controls. Continue independent unblocked work when a separate capability is gated.

## Direct-impact documentation rule

Create or retain a document only when it directly protects or changes Professor behavior, scientific correctness, security/privacy, data integrity/provenance, component compatibility, verification of a critical behavior, reliable operation/maintenance, or an active owner decision affecting one of those outcomes. If that direct impact cannot be stated, do not create the document and remove redundant or superseded copies. Do not produce status reports, registers, matrices, audit narratives, or traceability packages solely for administrative completeness. Preserve canonical approved sources and only the technical contracts needed to implement and verify the software correctly.

## Repository collaboration conventions

- Use a short-lived branch named `work/<wp-or-phase>-<purpose>`, `feat/<purpose>`, or `fix/<purpose>`; keep the purpose specific.
- Use one-purpose commits with `type: imperative summary` (for example `feat:`, `fix:`, `test:`, `build:`, `docs:`, or `refactor:`). Do not rewrite shared history or force-push.
- Integrate through a pull request targeting `main`; the PR description should state the actual software outcome, changed scope, and verification evidence. Do not require an independent reviewer as a gate.
- Use version tags `vMAJOR.MINOR.PATCH`; release-candidate tags use `vMAJOR.MINOR.PATCH-rc.N`. CI and quality checks run on `v*` tags as well as pull requests and the active integration branches.

## Evidence and implementation discipline

Distinguish documentation, design, implementation, demonstrated capability, and acceptance evidence. Never claim capability from prose or file creation alone. Verify engineering correctness and realization of the Professor identity.

Inspect existing V3 work before rebuilding. Reuse, adapt, or replace existing work only with evidence and rationale; avoid duplicate work.

## V3 boundary

The owner-approved `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` expands V3 to patient-specific clinical decision support and real patient records, with qualified-professional review. Its controlled record and impact register are `docs/OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md` and `docs/OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md`. The prior non-clinical/synthetic-only/no-patient-data/no-recommendation restrictions are superseded within that scope. Synthetic data remains mandatory for demonstrations, development fixtures, automated tests, benchmarks, and other non-production evaluations. Patient data must remain distinct from synthetic data and general scientific knowledge.

The owner decision does not itself reconcile technical contracts or establish implemented, verified, scientifically validated, regulatory-compliant, or accepted capability. Until relevant security, privacy, storage, authorization, audit, retention, provenance, professional-review, and recovery contracts and evidence are reconciled, do not enable real patient-data processing or clinical recommendations. Technical integrity and security remain in scope. External legal, licensing, authority, and governance determinations must not become system workflows, fields, checks, gates, triggers, or automated decisions.

If Catalog requirements appear to conflict with existing V3 decisions or scope, surface the exact conflict and propose a traceable resolution. Do not silently weaken either.

## 92-domain registry succession (owner direction, 2026-12-02; current evidence 2026-12-30)

The owner-directed 92-domain inventory is the active supporting-registry baseline; the historic 80-domain inventory is superseded for that supporting purpose. The active candidate is `docs/DOMAIN_REGISTRY_92_CONTROLLED_SUCCESSOR_v1.1.csv`, identified by its companion `docs/DOMAIN_REGISTRY_92_CONTROLLED_SUCCESSOR_v1.1.md` (effective 2026-12-26). It supersedes the reconstructed v1.0 artifact as the active candidate. The v1.1 CSV has 92 rows, unique IDs D-001 through D-092, 92 unique names, and all 12 defined columns populated (Git blob SHA: `e185386c04cfa37ab869ef5bc623b75f20711852`).

**Do not treat v1.1 as semantically accepted or as closure evidence.** The current Catalog mapping file has 3 exact-name matches marked review-required and 89 rows with no defensible mapping. The v1.1 register has one repeated generic dependency statement across all 92 rows and only eight distinct family patterns for boundaries, lifecycle, relationships, component profiles, and verification expectations. All 92 rows remain `REGISTERED_DESIGNED_NOT_IMPLEMENTED`. Row-level Catalog mapping and substantive semantic assessment remain open.

V2 Project Catalog v1.0 remains the controlling requirements baseline, and D02 rev15.13 remains architecture/technical direction. The supporting registry does not amend Catalog v1.0 paragraph 240 or D02 O29/O30: their exact source wording still specifies 80 specialty domains. Preserve the exact Catalog/D02 source wording and only the evidence needed to resolve the still-open O29/O30 source/responsibility dependency. Do not infer that the 92-domain succession closes O29/O30 or authorizes implementation/acceptance. Keep dependent O29/O30 work blocked until the source/responsibility reconciliation and explicit requirement disposition are resolved; unrelated engineering must continue. Do not create or retain phase-status reports, review packets, snapshots, or duplicate traceability artifacts solely to preserve the history of this issue. See `docs/DECISIONS.md` entry `OWNER-DECISION-2026-12-02-DOMAIN-REGISTRY-SUCCESSION`, `docs/DOMAIN_REGISTRY_92_CONTROLLED_SUCCESSOR_v1.1.md`, `docs/DOMAIN_REGISTRY_92_CATALOG_MAPPING_v1.0.csv`, and `docs/DOMAIN_REGISTRY_SUCCESSION_IMPACT_REGISTER_2026-12-02.md`.
## Owner-directed primary evidence assessment policy (2026-12-30)

`OWNER-DECISION-2026-12-30-PRIMARY-EVIDENCE-ASSESSMENT` in `docs/DECISIONS.md` removes independent reviewer assignment, independent sign-off, reviewer availability waits, and independent-review artifacts as mandatory project gates. Active V3 work uses primary evidence assessment with direct source/evidence inspection, documented rationale, gaps, status, traceability, and integrity checks. Substantive technical architecture review, verification, validation, tests, security/data-integrity checks, and acceptance evidence remain in force where required. Immutable adopted sources and frozen records remain unchanged; superseded independent-review wording in them is historical/source wording and is not an active operational gate.

