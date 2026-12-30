## Current use (2026-12-30)

This file is a dated readiness snapshot, not a current blanket implementation gate. Use the slice-based readiness rule in `docs/technical-specifications/TS-V3-SPECIFICATION-STANDARD.md`: a bounded task may proceed when its own behavior, interfaces, material risks and executable checks are sufficiently defined. Historical PARTIAL/MISSING labels do not block unrelated or independently specified work. Explicit technical dependencies and source-defined gates still apply.

# V3 Work-Package Specification Readiness

**Authority:** V3 execution plan rev1.1; Catalog v1.0; owner-accepted D02 rev15.13 and D04.  
**Purpose:** Show which initial-release packages have existing bounded acceptance evidence and which plan-aligned packages now have specification records.  
**Implementation:** None performed by this record.

| Work package / plan scope | Technical specifications | Existing evidence / status | Readiness and prerequisite |
|---|---|---|---|
| WP-3.1 module boundaries | TS-V3-COMPOSITION; TS-V3-APPLICATION; D04 component boundaries | `reports/wp-3.1-module-boundaries-execution-report.md`; accepted bounded architecture | Bounded scope accepted; no expansion.
| WP-3.2 runnable skeleton | TS-V3-API; TS-V3-COMPOSITION; TS-V3-APPLICATION; TS-V3-UI | `docs/work-packages/WP-3.2-acceptance-and-integration-decision.md`; `reports/wp-3.2-execution-report.md` | Bounded foundation accepted. Does not imply full UI or later component capabilities.
| WP-4.1 scientific data/evidence contracts | TS-V3-DOMAIN; TS-V3-APPLICATION; existing `docs/WP-4.1-data-contracts.md` | `reports/wp-4-1-data-contract-acceptance-2026-11-02.md`; prior bounded checks | Existing code/test status applies only to named checklist and environment; no fresh verification in this task.
| WP-4.1 local synthetic evidence/claim integrity (same ID, distinct scope) | TS-V3-DOMAIN; TS-V3-APPLICATION; TS-V3-API; TS-V3-PERSISTENCE; `docs/work-packages/WP-4.1-evidence-claim-integrity.md` | Package record describes implemented bounded flow and known partial conflict/history behavior | Partial. Preserve the numbering/scope conflict; this register distinguishes the two specs by ID and named scope.
| WP-4.2 scientific record persistence | TS-V3-PERSISTENCE; TS-V3-DOMAIN; TS-V3-COMPOSITION | `docs/WP-4.2-scientific-record-persistence.md` | Partial: PostgreSQL run evidence is historical and separately scoped; canonical app integration/configuration has not been established by this task.
| WP-4.3 provenance/reconstruction | TS-V3-EVIDENCE; TS-V3-DOMAIN; TS-V3-PERSISTENCE | `docs/WP-4.3-evidence-provenance.md` | Bounded reconstruction contract; durable tamper-evident storage and source-byte acquisition/re-hash remain out of the existing package scope and map to A-15/A-06.
| Phase 3 A-17 verification harness | TS-V3-A-17; TS-V3-QUALITY | Existing tests/validator and historical WP-2.3 reports | Specification complete for design; cross-project evidence manifest integration remains to implement/verify.
| Phase 5 A-06 source/retrieval | TS-V3-A-06 | Runtime implementation and evidence are in progress | Explicitly supplied real scientific/pharmaceutical source material is in scope independently of patient-data readiness. Synthetic data remains mandatory for development, demonstrations, tests and benchmarks. Patient-record processing remains separately gated pending technical safeguards. |
| Phase 6 A-07/A-08 qualification and claim graph | TS-V3-A-07; TS-V3-A-08 | Partial domain types; no complete qualification service | Dependent on A-06 and A-15 contracts.
| Phase 7 A-03 capability registry | TS-V3-A-03 | No runtime registry service | Specified; future implementation and evidence pending.
| Phase 8 A-01/A-04/A-05 intake/planning/scheduling | TS-V3-A-01; TS-V3-A-04; TS-V3-A-05 | A-01 current request handling is bounded in existing API; planner/scheduler not implemented | Future package work; scheduler remains disabled until an authorized route/tool contract exists.
| Phase 9 A-09 reasoning/synthesis | TS-V3-A-09 | No reasoning engine selected or integrated | Output contract specified; engine selection/configuration is not implied by this specification.
| Phase 10 A-10/A-11/A-13 | TS-V3-A-10; TS-V3-A-11; TS-V3-A-13 | Scientific-record pieces and project documents exist; no unified services | Future packages; external owner-held decisions remain out of scope as software behavior.
| Phase 11 A-16 lifecycle packs | TS-V3-A-16 | No lifecycle pack catalog | Pack format specified; pack content must use approved sources and synthetic educational scenarios.
| Phase 13 A-02 workbench | TS-V3-A-02; TS-V3-UI v1.1 PARTIALLY COMPLETE | Current UI is a status shell | Partial design contract: UI/accessibility scenarios specified; API result-read/export/cancel contracts and A-11 export schema remain incomplete. No implementation handoff until register gaps close. WP-A02-T01 screens/API/session/validation; T02 accessibility/security; T03 A-11 export; T04 synthetic E2E and A-17 evidence. Dependencies: API/OpenAPI and A-11 artifact contract; A-12 only for protected actions.
| Phase 14 A-12 technical authorization | TS-V3-A-12 | No authentication/authorization behavior in current app | Future security package; must precede protected execution/write operations.
| Phase 16 A-14/A-15 evaluation and durable provenance | TS-V3-A-14; TS-V3-A-15; TS-V3-EVIDENCE | Operational logging exists; no durable append-only audit service | Future package; ordinary JSON logs do not satisfy A-15.
| Phases 17â€“22 integration, acceptance, reliability, release, operation | All applicable TS-V3 component specs; A-17 | No complete initial-release integration/acceptance evidence | Dependent on prior phases, executable specifications, implementation, verification and owner release decision.

## Minimum package execution information

For each bounded task, keep only the information needed to execute and verify it: intended observable outcome, applicable existing source/spec references, real prerequisites, affected code area, executable checks and expected results. Put this in the task/PR or existing package record when practical. Do not create a separate package dossier, duplicate traceability matrix, evidence register or narrative report unless a material risk, architecture change, release handoff or explicit source requirement makes it necessary. This readiness table is a historical map of known package relationships, not a prerequisite to begin every task.

## WP-A02 execution record

Objective: implement the local result workbench and artifact rendering under A-02. Scope: local synthetic educational/presentation flow. Exclusions: clinical recommendation/validation, external transfer, legal/licensing/authority/governance workflow, identifiable patient data, and new service boundaries. Required specs: TS-V3-A-01, A-02, API, APPLICATION, DOMAIN, COMPOSITION, UI, A-11, A-12 (only for protected actions), PERSISTENCE, EVIDENCE, A-17. Ordered tasks: T01 screens/API/session/validation; T02 accessibility/security/error states; T03 A-11 export and integrity; T04 cross-component E2E and evidence. Deliverables: typed UI, JSON artifact export, PDF only if an approved deterministic renderer exists, accessibility report, E2E results, hashes/manifest. Acceptance: TS-V3-UI sections 4â€“6. Verification: browser/API contract, keyboard and assistive technology, validation and failure injection, export round-trip/hash, boundary/security checks using synthetic fixtures. Evidence: A-17 report with build/environment/test/fixture hashes and limitations. Exit: all mandatory scenarios pass and no critical/serious accessibility, integrity, privacy, or boundary defects. This record is specification only; no implementation is authorized or performed here.

## Updated specification readiness disposition — independent content review (2026-11-07)

The 25-entry canonical register has been reviewed against actual document content. The matrix's prior generic COMPLETE labels were not accepted as proof. TS-V3-A-01 and TS-V3-A-02 retain COMPLETE — VERIFICATION PENDING at their bounded component scope; remaining specifications are PARTIALLY COMPLETE pending concrete shared schemas/contracts, measurable limits, task-level acceptance/evidence, or component-specific gaps. See `docs/TECHNICAL_SPECIFICATION_REGISTER.csv`, `docs/TECHNICAL_SPECIFICATION_DIMENSION_MATRIX.csv`, and `docs/TECHNICAL_SPECIFICATION_INTERFACE_VALIDATION_2026-11-07.md`. This design readiness finding does not imply implementation/runtime verification.

WP-A02 remains design-partial: UI tasks are ordered as T01 screens/request states; T02 accessibility/security/error states; T03 export against A-11/API contract; T04 cross-component E2E and A-17 evidence. T03/T04 are blocked on concrete API read/export/cancel/error and A-11 artifact contracts. Protected actions remain unavailable until A-12.

All other package scope identities remain unchanged. Duplicate WP-4.1 and WP-4.1 scope identities and the plan's duplicate WP-4.1 labels remain unresolved under governance; do not renumber. WP-3.1/WP-3.2 historical bounded acceptance is not generalized to future capability scope.


## WP-A06 parser advisory remediation - 2026-12-25

The Phase 5 A-06 ingestion adapter now pins pypdf 7.4.2 following the audit finding for 6.21.4. Focused PDF and source registry tests passed after the upgrade, as did the full backend suite, static checks and dependency audit. This is an implementation increment within the existing WP-A06 identity, not a phase exit or a new Work Package. Existing Applied Therapeutics checkpoint records retain their original parser provenance and were not rewritten; the overall ingestion state remains partial.
