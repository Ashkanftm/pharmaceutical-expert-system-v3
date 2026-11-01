# WP-1.2 — Decompose Pharmaceutical Capabilities

**Status: STARTED — inventory provisional; decomposition scaffold incomplete. Do not treat as authorization or completion.**

## Authority, versions, and scope boundary

WP-1.1 status is recorded in [`WP-1.1-status-report.md`](WP-1.1-status-report.md). Its available repository output does not name an authoritative discipline inventory. The list below is therefore **PROVISIONAL for owner review**, not an adopted replacement scope. No discipline is established as formally in-scope by this artifact.

Controlling V3 working sources inspected:

- `docs/V3_WORKING_BASELINE.md`, dated 2026-10-27: local, non-clinical educational/presentation boundary and V3-specific design direction.
- `docs/EXECUTION_PLAN.md`: operational plan; explicitly not source-authority decision, formal gate approval, clinical validation, or production authorization.
- `docs/V3_READINESS.md`: Subplan A HOLD / NOT PASSED, with source gaps and applicability limits.
- `evidence/subplan_a/source_inventory.csv`: exact available historical source identities. D02 rev15.7 SHA-256 `b495cd1e8eda991a6c7259977c2fb5d0640ebe7a2450ac93b20fe2be458a831f`; D03 v1.0 content reissue SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; D04 v1.1 SHA-256 `482a0c7c9cdd5edc4f024aa1a5b4b3964caecf3d7ba26cb6d1fc54daad2fea56`; Roadmap v1.7 current SHA-256 `3f971687fe93e06a59fce76e0694b3820144c27ee4702701074b1f8428c29a75`. D02 rev15.8, D04 v1.2, and named execution plan v2.1 are absent/unverified per `docs/V3_READINESS.md`. Historical sources do not automatically define V3 scope.
- `evidence/subplan_a/v3_working_baseline/d02_topics_v3_working.csv`: 25 historical topic keys with V3 scope dispositions; source hash ties to D02 rev15.7. `AT-001` AI orchestration is LATER_PACKAGE; this is a topic inventory, not a pharmaceutical discipline list.
- `evidence/subplan_a/v3_working_baseline/d04_components_v3_working.csv`: historical architecture components A-01–A-17 and proposed V3 allocations; not a discipline taxonomy.

The provisional rows are planning lenses drawn from the current V3 educational assessment flow and historical inventories; they must be confirmed, merged, removed, or replaced by the owner before being treated as scope. Historical D02/D04 material supplies traceability context only. The active system-scope boundary in `docs/DECISIONS.md` excludes governance, legal/regulatory, licensing/permitted-use, and organizational approval determinations from system responsibilities.

## Provisional inventory and decomposition scaffold

Every row has all required fields. `UNVERIFIED` means no source-backed V3 decision or evidence has been established. `DECISION REQUIRED` marks an owner/specialist scope decision. Keep scientific computation separate from AI interpretation/orchestration; no scientific computation is currently asserted as implemented or authorized.

| ID / provisional discipline | 1.2.1 Responsibilities | 1.2.2 Scientific tasks | 1.2.3 Required input data | 1.2.4 Reference knowledge | 1.2.5 Software / external tools | 1.2.6 Computational operations | 1.2.7 Expected outputs | 1.2.8 Assumptions / limitations | 1.2.9 Dependencies on other disciplines | 1.2.10 Specialist review | 1.2.11 Objective acceptance tests | 1.2.12 Failure / escalation conditions |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P-01 Evidence and source appraisal | Provisional: capture source provenance and link evidence to claims, consistent with current V3 workflow. | Scientific appraisal criteria and appraisal tasks: UNVERIFIED; no autonomous appraisal assumed. | Synthetic demonstration inputs; data rights and permitted-use decisions remain external owner responsibilities. Schema/quality requirements UNVERIFIED. | V3 provenance/claim model; authoritative scientific appraisal references DECISION REQUIRED. | Existing V3 workflow; external source services/tools UNVERIFIED and not authorized by this scaffold. | Provenance validation and linking are software operations; scientific appraisal computation UNVERIFIED. | Provenance-bearing evidence records and explicit claim links; appraisal output UNVERIFIED. | Linkage does not establish truth; clinical/scientific validity not established. | P-02; other links UNVERIFIED. | Qualified evidence specialist DECISION REQUIRED for scientific appraisal criteria. | Structural/provenance acceptance criteria DECISION REQUIRED; no scientific threshold invented. | Missing/invalid provenance or unsupported appraisal -> apply technical/scientific quality handling. The system does not assess rights or permitted use. |
| P-02 Pharmaceutical claim and assessment | Provisional: record a human-entered assessment, uncertainty, rationale, and conflicts under current WP-V3-01 scope. | Scientific inference/recommendation tasks UNVERIFIED and out of current V3 capability claims. | Claim, linked evidence, uncertainty, rationale, conflict data; detailed domain requirements UNVERIFIED. | Current V3 domain records and explicit non-clinical boundary; domain knowledge standard DECISION REQUIRED. | Existing backend workflow/API; external tools UNVERIFIED. | Separate deterministic validation/recording from scientific calculations; calculation set UNVERIFIED. | Recorded assessment with provenance, uncertainty and conflict visibility; not validated scientific truth. | Human-entered outcome; no clinical recommendation or validation claim. | P-01; other disciplines UNVERIFIED. | Pharmaceutical/scientific specialist review DECISION REQUIRED before defining scientific criteria. | Existing WP-V3-01 criteria apply to that package only; WP-1.2-specific objective tests DECISION REQUIRED. | Unlinked evidence, missing uncertainty/provenance, or implied clinical validity -> reject/escalate. |
| P-03 AI interpretation and orchestration | Provisional planning lens only; D02 AT-001 is LATER_PACKAGE in working inventory. | AI-generated scientific interpretation is not an established V3 task; orchestration scope DECISION REQUIRED. | Technical inputs, model/tool identity and provenance requirements UNVERIFIED; organizational/legal permissions are outside system scope. | Applicable V3 scientific/technical decisions and qualified scientific references UNVERIFIED. Governance decisions are outside system scope. | No external model/tool call is established by this scaffold; candidates UNVERIFIED. | Keep AI interpretation/orchestration distinct from scientific computations; operations and autonomy limits DECISION REQUIRED. | No output contract defined; candidate output must preserve uncertainty/provenance and human review if later scoped. | No autonomous clinical/consequential action. | P-01/P-02 dependencies are proposed only; others UNVERIFIED. | AI, pharmaceutical and safety specialist review DECISION REQUIRED. | Objective tests and thresholds DECISION REQUIRED; none invented. | Untraceable model/tool, boundary violation, unsupported claim, or unsafe escalation -> stop and refer to owner. |
| P-04 Pharmaceutical domain lifecycle capabilities (unpartitioned) | Provisional placeholder to avoid inventing a lifecycle discipline breakdown; exact responsibilities DECISION REQUIRED. | Tasks and lifecycle subdisciplines DECISION REQUIRED. | Inputs UNVERIFIED. | Source selection/applicability DECISION REQUIRED; D02/D04 versions above have known authority/version limitations. | Software/tools UNVERIFIED. | Scientific operations UNVERIFIED; keep separate from AI operations. | Outputs UNVERIFIED. | Historical inventories are not adopted V3 scope. | Dependencies UNVERIFIED. | Relevant specialist roles DECISION REQUIRED. | Objective acceptance tests DECISION REQUIRED. | Scope/source conflict or missing qualified reviewer -> escalate to owner; do not decompose by guess. |

## Open decisions and evidence gaps

1. Owner to identify/approve the authoritative discipline inventory and exact intended-use output that governs it; reconcile the reported WP-1.1 completion with repository artifacts.
2. Owner/source authority to confirm whether available D02 rev15.7, D04 v1.1 and Roadmap v1.7 are planning references or authorized scope sources for WP-1.2; requested later D02/D04 and plan versions remain absent/unverified.
3. Qualified specialists to establish discipline-specific responsibilities, scientific tasks, reference knowledge, calculation methods, acceptance thresholds, review roles, and failure criteria.
4. External owner responsibility: determine any legal, licensing, permitted-use, classification, or retention obligations for data outside the system. GAP-07 does not authorize system rights workflows or checks.
5. After inventory approval, replace the lifecycle placeholder with source-traceable discipline rows, then complete each field and verify cross-discipline dependencies and objective tests.

## Bounded next steps / execution checklist

- [ ] Obtain or identify authoritative WP-1.1 intended-use output and acceptance evidence; record exact path/version/hash and owner disposition.
- [ ] Obtain owner confirmation of the discipline inventory; preserve all additions/removals with rationale and source traceability.
- [ ] Bind applicable source versions and resolve applicability/authority gaps before deriving requirements from historical sources.
- [ ] Expand each approved discipline across fields 1.2.1–1.2.12; retain UNVERIFIED / DECISION REQUIRED where evidence is absent.
- [ ] Separate scientific calculations from AI interpretation/orchestration in task, dataflow, software, and output definitions.
- [ ] Obtain qualified specialist review of scientific tasks, methods, references, and acceptance criteria.
- [ ] Define objective acceptance tests and failure/escalation conditions; link each to source and discipline ID.
- [ ] Run documentation checks for required-field coverage, unique IDs, local links, and formatting; record commands/results.
- [ ] Update this status only when evidence supports the change. WP-1.2 remains incomplete until approved inventory and required decomposition/review evidence exist.

**Phase status:** Phase 1 overall status is unchanged. This scaffold makes no phase-level disposition.
