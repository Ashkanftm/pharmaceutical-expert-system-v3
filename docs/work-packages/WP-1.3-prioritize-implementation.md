# WP-1.3 — Prioritize Implementation

> **Current scope and priority correction — 2026-12-30:** This analysis predates the owner-approved clinical scope expansion. Its blanket recommendation to defer clinical recommendations and patient-specific outputs is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. Those capabilities are now within V3's intended scope, but remain technically gated: do not enable real patient-data processing or clinical recommendation execution until the required security, privacy, authorization, storage, audit, retention, provenance, uncertainty, recovery, and qualified-professional review contracts are implemented and verified. This is not a clinical validation or production-readiness claim.
>
> **Execution priorities:** (1) continue the current authorized engineering sequence and close the exact Phase 2 architecture/design blockers using primary evidence assessment; (2) continue Phase 5 real scientific/pharmaceutical source ingestion independently of patient-data readiness; (3) implement and verify reusable security, data-integrity, provenance, persistence, and recovery foundations; (4) keep synthetic fixtures mandatory for all non-production evaluation; and (5) enable patient-specific workflows only after their exact technical prerequisites pass. Do not block scientific-source work or unrelated WP tasks on patient-data readiness.
>
> The scope expansion is already owner-approved; do not ask for a second intended-use approval. Qualified-professional review remains a clinical-output workflow requirement, not a substitute for software safeguards. External legal, licensing, regulatory, ethical, and professional-governance adjudication remains outside the software.
>
> **Documentation reduction:** this WP is a prioritization instrument, not a requirement to produce a second release framework, another full dependency register, or a new approval package. Retain the existing evidence and update only the decisions and WP/task dispositions that change implementation order. Prefer executable acceptance criteria and existing test/CI evidence over narrative reports.

**Status: WORKING ANALYSIS — recommendations are provisional and are not owner approval, scientific review, release authorization, or a Phase 1 disposition.** WP-1.2 remains OPEN; its discipline inventory and scientific criteria remain provisional. Phase 1 remains PENDING as directed; this document does not change it.

## Evidence basis and boundary

Repository facts below are based on the V3 README, working baseline, first implementation package, execution plan, architecture index, decisions, WP-1.1 status report, WP-1.2 decomposition, and present package/test layout. Existing package outcomes are reported by those records and were not re-verified here. WP-1.1 is owner-reported complete, while its repository-evidence completion is partial and no dedicated approved intended-use artifact was found. The repository states a local, non-clinical educational/presentation scope: use synthetic demonstration data; external legal, licensing, and permitted-use determinations remain outside system scope; do not use identifiable patient data, issue clinical recommendations, or make production/validation claims. V2 and predecessor repositories remain read-only.

The working baseline describes the backend domain/application workflow, API, React UI, and optional SQLite persistence. WP-V3-01 records a local evidence-linked assessment flow as PASS based on its report; WP-V3-02 is PARTIALLY VERIFIED, with rendered UI evidence still NOT VERIFIED. The README says provenance links do not establish claims. WP-1.2 explicitly says its disciplines and scientific acceptance criteria are unverified/decision-required. These implementation facts do not establish scientific validity.

Labels used below: **Fact** means explicitly documented or present in the inspected V3 repository; **Recommendation** means this package's proposed ordering; **Open** means authority, scope, data, or criteria are not established. The repository does not provide an authoritative WP-1.3 release definition or approved discipline inventory, so mandatory release capability recommendations below are provisional pending owner/specialist confirmation.

## 1.3.1 Mandatory release capabilities (provisional recommendation)

For the current local educational/presentation boundary, recommend a release candidate include: (a) one complete synthetic evidence-linked assessment workflow; (b) explicit provenance, claim-evidence linkage, uncertainty and conflict display; (c) clear human-entered/non-clinical/unvalidated labeling; (d) accurate temporary-versus-persistent storage indication and documented operator handling; (e) local loopback-only operation with malformed-input/error handling; (f) reproducible backend/frontend checks and documented outcomes; and (g) scoped known limitations. These align with WP-V3-01 and WP-V3-02 criteria and existing limitations.

**Open:** owner to confirm release meaning, supported user/task, operating environment, minimum acceptance thresholds, whether partially verified persistence is release-blocking, and authority for the release decision. This list is not an approved release gate.

## 1.3.2 Foundational cross-discipline capabilities

**Recommendation:** prioritize shared capabilities before adding domain breadth: scientific provenance metadata (excluding rights/licensing fields); stable evidence/claim/assessment identifiers and validated links; traceable uncertainty/conflict representation; deterministic workflow and error handling; a storage-independent domain boundary; consistent API/UI status and notices; synthetic fixtures; and repeatable structural, integration, and UI acceptance evidence. These support provisional WP-1.2 lenses P-01 (evidence/source appraisal) and P-02 (claim/assessment), without claiming scientific appraisal or inference.

**Fact:** current architecture already separates domain, application, API, infrastructure and frontend; repository protocol supports in-memory and SQLite adapters. **Open:** discipline inventory, cross-discipline ownership, specialist reviewers, and discipline-specific acceptance remain unapproved under WP-1.2. AI interpretation/orchestration is a protocol-only port / later-package topic, not a current capability.

## 1.3.3 Capabilities with objective numerical outputs

Prioritize only numerical outputs whose meaning and validation can be specified deterministically. Candidate engineering outputs are counts of records/links/conflicts, completeness/validation counts, latency and throughput under a defined synthetic workload, persistence/recovery counts, and test coverage of explicit cases. Candidate scientific outputs (for example potency, exposure, toxicity, dose, ranking, or efficacy metrics) have no repository-backed methods, reference knowledge, validated datasets, thresholds, or specialist acceptance. They are **deferred/open**, not release requirements.

**Open:** owners/specialists must define units, input quality, algorithms, uncertainty, numerical tolerances, reference datasets and validation design before any scientific numerical output is implemented or described as meaningful. No scientific threshold is invented here.

## 1.3.4 Data-dependent work (external owner decisions)

**Fact:** GAP-07 records unresolved external dataset disposition. The system may preserve technical identity and scientific provenance for reproducibility, but does not assess rights, licensing, permitted purpose, or compliance. Those determinations remain with the owner externally.

**Recommendation:** current prioritization should be demonstrable with synthetic fixtures. Scientific and technical suitability, provenance, integrity, representativeness, and reproducibility remain system concerns. Any external determination about data rights, licensing, permitted use, or compliance is the owner's responsibility and must not be represented as a system check or gate.

## 1.3.5 High safety/scientific-risk capabilities

Defer clinical recommendations, dose/treatment selection, diagnosis, safety/efficacy claims, autonomous scientific interpretation, generated claims presented as established fact, external actions, patient-level outputs, and deployment beyond local loopback. The repository's baseline excludes these and provides no scientific validation, clinical evidence, authentication infrastructure or production authorization. AI orchestration and broad lifecycle execution are also explicitly outside WP-V3-01.

Any later proposal requires an explicit intended-use and technical security-boundary decision, qualified specialist review, suitable scientific evidence, defined methods and measurable acceptance, and independent scientific validation appropriate to the intended claim. Legal/regulatory interpretation and authorization remain external owner responsibilities, not system capabilities. Passing software tests does not establish scientific validity.

## 1.3.6 Dependency map

```mermaid
flowchart TD
  A[Owner confirms intended use and release criteria — OPEN] --> B[Confirm WP-1.2 discipline inventory — OPEN]
  B --> C[Define shared provenance, linkage, uncertainty and error contracts]
  C --> D[Complete synthetic local evidence-linked workflow]
  D --> E[Verify API, UI, storage indication and local boundary]
  E --> F[Release evidence review — owner decision OPEN]
  G[External owner data obligations — OUTSIDE SYSTEM] --> H[Dataset use decision by owner — EXTERNAL]
  I[Specialist methods, thresholds and validation — OPEN] --> J[Scientific numerical outputs — DEFERRED]
  K[Security/intended-use decision + independent evidence — OPEN] --> L[Clinical, external or production capabilities — DEFERRED]
```

**Interpretation:** the D-to-E path is an engineering candidate supported by existing V3 capability; A, B and final release criteria are external owner decisions. G is external to the system; I and K concern scientific and technical work. The diagram is a proposed dependency model, not an approved plan.

## 1.3.7 Smallest useful end-to-end workflow

**Candidate:** using only synthetic data, register a source with title/URI/retrieval time, create a claim linked to that evidence, enter a human assessment with uncertainty/rationale and any conflict, then view the saved result with provenance, non-clinical/unvalidated notice, and accurate storage mode. Exercise success and invalid/missing-link cases through the local API and UI.

This is the smallest useful candidate because WP-V3-01 and current domain/UI/API describe these records and actions, and backend/frontend tests cover related behavior. Optional persistence makes restart behavior testable. However, WP-V3-02 rendered UI acceptance remains NOT VERIFIED, and this task did not run implementation checks. Therefore the candidate is grounded in existing capabilities but not asserted as fully accepted or selected as a release workflow until owner criteria are confirmed and remaining evidence is reviewed.

## 1.3.8 First workflow selection: value, testability, dependencies, risk

Scores are planning judgments, not measured product evidence: 1 = low, 3 = medium, 5 = high. “Risk” is residual implementation/scope risk (higher is safer/lower risk). Dependency score reflects readiness (higher means fewer unresolved prerequisites).

| Candidate | Value | Testability | Dependency readiness | Risk/safety | Evidence and decision |
|---|---:|---:|---:|---:|---|
| A. Synthetic evidence-linked assessment, local API/UI | 4 | 5 | 4 | 5 | Existing records, workflow, API/UI and tests; WP-V3-01 acceptance reported PASS. Rendered WP-V3-02 UI evidence remains open. **Preferred engineering candidate; provisional.** |
| B. Scientific numerical analysis (potency/exposure/etc.) | 4 | 2 | 1 | 1 | No methods, numerical acceptance, datasets or specialist review established. **Defer.** |
| C. AI interpretation/orchestration | 3 | 2 | 2 | 1 | Protocol-only port; historical working topic says later package; no output contract or scientific quality criteria. **Defer.** |
| D. Non-synthetic dataset-dependent workflow | 3 | 2 | 1 | 2 | External owner data decision required; scientific suitability and reproducibility remain to be established. **Defer pending technical/scientific criteria.** |

**Decision:** select Candidate A only as the first engineering workflow recommendation, not as an owner-approved release priority. Its value and testability are evidenced by current V3 implementation and WP-V3-01 criteria; dependency readiness is comparatively strongest; scope risk is lowest under the existing local/non-clinical boundary. Confirm release criteria and close relevant UI evidence before claiming release readiness. If owner confirmation is unavailable, Candidate A remains a documented candidate rather than authorized release scope.

## 1.3.9 Measurable exit criteria

WP-1.3 analysis may be considered complete for planning when all of the following have evidence: (1) owner-confirmed intended use and release boundary, or explicit recorded open status; (2) WP-1.2 remains explicitly OPEN with provisional disciplines visible; (3) each prioritized capability maps to an existing repository component or is marked as a recommendation/open dependency; (4) chosen workflow has explicit input, steps, outputs and failure cases; (5) each numeric output has units/method/tolerance/reference and validation owner, or is deferred; (6) each real-data dependency has technical identity, scientific provenance, sensitivity/access, retention and representativeness evidence, or remains open; external legal/permitted-use decisions remain outside the system; (7) high-risk capabilities and deferrals are explicit; (8) proposed workflow acceptance includes synthetic end-to-end success, invalid provenance/link rejection, uncertainty/conflict visibility, correct storage mode and boundary/notice verification; and (9) documentation IDs, local links, duplicate-ID scan and whitespace checks pass.

No numerical scientific pass threshold is asserted. Engineering thresholds for latency, scale, availability and storage capacity are **Open** until a target environment and use case are confirmed. Existing historic test results are not rerun or counted as new evidence by this document.

## 1.3.10 Explicit deferrals

- Resolve WP-1.2 authoritative discipline inventory, roles and scientific acceptance criteria; keep WP-1.2 OPEN.
- Confirm WP-1.1 intended-use approval evidence and owner release definition.
- Use synthetic data for current demonstration. Any legal, licensing, or permitted-use determination for other data remains external owner responsibility and must not become system functionality.
- Define and validate scientific calculations, reference knowledge, units, thresholds and specialist review before exposing scientific numerical outputs.
- Defer AI interpretation, autonomous orchestration, external model/tool calls, broad lifecycle coverage, recommendations and consequential actions.
- Defer public/network deployment, production operation, authentication/security expansion, and clinical/patient use pending explicit scope/security decisions and appropriate evidence.
- Complete WP-V3-02 rendered UI verification and any owner-defined release checks; its partial status is not converted here.
- Do not alter source authority, historical gate dispositions, Phase 1 status, V2 or predecessor repositories, runtime/application code, or existing user data as part of this analysis.

## Open decisions and next action

Owner confirmation is needed for the release definition, WP-1.2 discipline inventory, target operating conditions/performance needs, and whether Candidate A is the selected workflow. Qualified specialist input is needed before scientific methods or numerical claims are scoped. External data rights/permitted-use decisions remain the owner's responsibility and are not system workflows.

**Next action:** review this provisional prioritization, confirm or revise the intended release boundary and first workflow, and keep unconfirmed items OPEN. Subsequent implementation work should remain within the local synthetic-data educational scope and produce criterion-linked engineering evidence.
