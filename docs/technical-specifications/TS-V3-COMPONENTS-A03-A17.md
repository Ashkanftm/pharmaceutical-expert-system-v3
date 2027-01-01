# V3 Component Technical Specifications: A-03 to A-17

**Version:** 1.0  
**Status:** BASELINE SPECIFICATION RECORDED — EXPANDED CLINICAL-SCOPE RECONCILIATION AND VERIFICATION PENDING  

> **Scope/review correction (2026-12-30):** Blanket non-clinical, patient-data, and recommendation restrictions in this v1.0 specification are superseded where they conflict with `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. The specification remains unreconciled for expanded scope; technical safeguards and synthetic non-production testing remain relevant. Where this specification uses “review” or “reviewer”, interpret it as domain/clinical workflow assessment or primary evidence assessment—not mandatory independent project reviewer assignment, sign-off, or availability. Clinical outputs require qualified-healthcare-professional review.

**Authority:** D03 Catalog v1.0; D02 rev15.13 is owner-accepted; D04 rev15.13 is owner-approved by the explicit 2026-11-07 decision in `docs/DECISIONS.md`; its immutable source carrier and verification JSON retain historical pending-approval wording, which must remain visible; execution plan rev1.1. 
**Shared standard:** [TS-V3-SPECIFICATION-STANDARD.md](TS-V3-SPECIFICATION-STANDARD.md)

## Shared implementation contract

> **Current disposition (2026-12-21):** The blanket scope restrictions below are superseded where they conflict with `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`. This v1.0 specification remains unreconciled for expanded clinical workflows; follow the controlled impact register before enabling patient-data or recommendation behavior.

All entries below are logical modules of the approved single local application. They do not create service/process boundaries. Interfaces are typed and versioned; request/response carries stable IDs, correlation ID, explicit status, provenance references, limitations, and stable errors. Validate before side effects, use atomic mutations, preserve immutable history by successor versions, bound retries to idempotent transient operations, and fail closed for protected technical actions. Software workflows for owner-held legal/licensing/authority/governance matters remain excluded. No numeric SLA is invented.

Every component package has ordered tasks T01 contract/schema, T02 behavior/failure/security, T03 integration and evidence. Verification records must bind exact spec/build hash, environment, test IDs, fixture hashes, expected/actual results, skipped/failed items, and limitations. “Verification pending” means no runtime claim is made here.

## TS-V3-A-03 — Domain Capability Registry

**Purpose/responsibility:** Provide versioned, deterministic capability definitions and resolve only declared operations to executable handlers. The registry is the runtime source of truth for what the Professor can and cannot execute.

**Current implementation:** `domain/capabilities.py` defines immutable `CapabilityDefinition`, `CapabilityState`, and `CapabilityRegistry`. Definitions currently contain ID/version, title, description, state, operations, Catalog clause references, limitations and patient/clinical review flags. A runtime snapshot allows one active version per capability ID and is sorted deterministically. `application/professor.py` resolves a command, checks state/operation/data class, and invokes only a registered handler. `composition.compose_professor()` registers executable structural record review and evidence/claim integrity review, partial local-source candidate retrieval when a source registry is composed, and two gated clinical capabilities. `GET /api/v1/professor/capabilities` exposes the registry.

**Current limitations:** Domain/stage taxonomy, typed schema references, prerequisites, risk model, verification-evidence binding, eligibility transitions, registry persistence and protected authoring are not implemented. The runtime does not infer capability from free text. A capability definition is not proof of scientific validity or acceptance.

**Rules/state/errors:** Duplicate capability IDs in one runtime snapshot, invalid definitions, unsupported operations, unknown capabilities, gated capabilities and prohibited patient-data operations fail closed. `AVAILABLE` and `PARTIAL` are executable only when a handler exists; `GATED` and `PLANNED` are not. No independent project-reviewer assignment or sign-off is required.

**Security/operations:** The registry is read-only at runtime. Patient data and clinical output remain disabled; no external legal/authority determinations are stored. Protected registry authoring and identity controls remain unimplemented.

**Acceptance/verification:** Unit tests cover deterministic ordering, active-version uniqueness, command payload immutability, explicit handler dispatch, unsupported operation rejection, patient-data denial, gated clinical execution, and registered-source retrieval. API tests cover capability discovery, structural review, source retrieval and task planning. CI is the verification authority for this implementation. **Dependencies:** A-01, A-08, A-12, A-17. **Plan/WP:** Phase 7 WP-A03; Phase 16 WP-A14. **Status:** PARTIALLY IMPLEMENTED — CI VERIFIED; full taxonomy, lifecycle governance and protected authoring remain open.

## TS-V3-A-04 — Task Planner and Decomposer

**Purpose/responsibility:** Produce a bounded acyclic task DAG with objective, scope, dependencies, inputs/outputs, acceptance checks and stop conditions. Execute eligible planned nodes in dependency order without implying that handler execution is acceptance.

**Current implementation:** \`application/task_planner.py\` defines immutable \`TaskNode\`, \`TaskPlanRequest\`, \`PlannedTask\` and \`TaskPlan\`. The planner validates unique IDs and dependencies, rejects unknown dependencies and cycles, enforces a 100-node and 20-level depth limit, produces deterministic topological order, and propagates blocked capability/prerequisite states while preserving independent ready tasks. \`Professor.plan()\` integrates it with the active capability registry and executable handler set. \`Professor.execute_plan()\` revalidates the plan against the current registry, requires exactly one explicit payload for each ready task, executes registered handlers sequentially in topological order, blocks dependents after a failed prerequisite, and continues independent tasks. Handler failures are recorded without converting handler execution into scientific acceptance. \`POST /api/v1/professor/plan\` and the A-12-protected \`POST /api/v1/professor/execute-plan\` expose planning and execution.

**Current limitations:** The planner does not infer intent from free text or generate task nodes automatically. The runner does not resolve input/output references, evaluate acceptance checks or stop conditions, persist plans/results, schedule asynchronous jobs, retry, cancel, or roll back already completed independent tasks. Task payloads are caller-supplied; the runner does not automatically pass one task's result to another.

**Rules/state/errors:** Unsupported, gated, planned or handler-less capabilities block the relevant node. A blocked or failed prerequisite blocks dependent nodes; unrelated ready nodes remain eligible. Invalid graphs and payload-key mismatches reject before execution. An \`executed\` task means only that its handler returned successfully; it is not an accepted or scientifically validated result.

**Acceptance/verification:** Tests cover deterministic topological order, cycle rejection, unknown dependencies, blocked propagation, preservation of independent ready work, depth bounds, handler-failure isolation, dependency blocking, payload validation and authorized API execution. CI run `52735441201` verifies the current code across Python 3.11–3.14.7, including live PostgreSQL adapter integration; Quality run `52735441197` passes. **Dependencies:** A-03, A-05, A-12, A-14. **Plan/WP:** Phase 8 WP-A04; Phase 17. **Status:** IMPLEMENTED IN CODE — CI VERIFIED; acceptance-check evaluation remains open.

## TS-V3-A-05 — Model/Tool Router and Execution Scheduler

**Purpose/responsibility:** Select the least-cost eligible configured route satisfying task-specific quality/risk/cost thresholds and schedule authorized bounded operations. Fixed configurable routing precedes any measured dynamic routing.

**Scope/interface/data:** RoutePolicy contains tool/version, eligibility constraints, thresholds, timeout, maximum attempts, concurrency, retryable codes, idempotence and cancellation contract. Output includes route rationale and attempt history. A-05 is an application port; no provider/tool adapter is enabled by this specification.

**Rules/failure:** Eligibility precedes ranking. Retry only declared transient idempotent operations and within bound. Cancellation prevents new side effects; uncertain partial effects are reported. Timeout, unavailable tool, policy rejection, partial result and retry exhaustion have distinct statuses.

**Security:** Least privilege through A-12; credentials are secret-store references; never log values; external calls disabled by default. **Acceptance/verification:** Fake adapter tests for timeout/retry/cancel/concurrency/idempotency/partial effects, deterministic routing and secret redaction. **Dependencies:** A-03, A-04, A-12, A-14, A-15. **Plan/WP:** Phase 8 WP-A05; Phase 15 WP-A15; Phase 19. **Status:** No adapters configured; specification complete, verification pending.

## TS-V3-A-06 — Source, Document and Retrieval Services

**Purpose/responsibility:** Ingest explicitly supplied scientific and pharmaceutical source artifacts, preserve exact bytes/hash/version where available from the acquisition adapter, parse stable chunks, and expose replaceable acquisition and retrieval adapters. Patient records are a separately classified data class and are not enabled until their controls are implemented and verified.

**Scope/interface/data:** SourceArtifact carries hash, byte size, media type, source ID/version, acquisition time and caller-declared source class. A declared scientific value is metadata only; it is not a verified classification of document content and does not establish that patient information is absent. This implementation performs no reliable patient-content detection. All format adapters reject a caller-declared patient class before parsing; this is enforcement of the declaration only, not content classification. Explicitly supplied real scientific/pharmaceutical source material is eligible for ingestion independently of patient-data readiness; demonstrated file adapters are restricted to a selected local artifact beneath an explicit root. Real patient records remain rejected until authentication, authorization, patient-data security, privacy, storage, audit, retention, isolation, professional-review, provenance and recovery controls are implemented and verified. Synthetic data is used for demonstrations, development, automated tests and benchmarks; it is not a blanket restriction on scientific source material. Patient-specific information must not be promoted into general scientific memory. Chunk ID derives deterministically from source hash, parser version and ordinal/locator. Retrieval result carries method/config version and relevance score. The ingestion integrity contract preserves exact acquired bytes at the raw-artifact boundary; parser-derived chunks and text do not replace the raw artifact. Incremental PDF page chunks persist separately from the immutable source artifact; the registry rehydrates chunks only for the requested source version, validates their source/version/digest/parser binding, and retains the reconstructed result in the process cache. Registered retrieval is blocked while ingestion is pending, in progress, interrupted or failed; partial ingestion is searchable only with an explicit partial-corpus warning.

**Rules/failure:** Hash before parse; parser is deterministic/versioned. PDF text extraction uses pypdf with bounded input bytes, page count and chunk count. Empty, partial, malformed, encrypted and unsupported PDF states remain visible. PDF chunks carry page or page/line locators and offsets into the normalized extracted-text stream. HTML excludes script/style/noscript/template content, extracts semantic blocks plus loose text with stable structural locators, and retains unterminated blocks with partial-extraction diagnostics; DOCX checks package entry count and aggregate uncompressed size before parsing main-body paragraphs/table rows plus header, footer, footnote and endnote text with stable part-specific locators; non-empty comments/glossary text and malformed auxiliary parts produce partial-extraction diagnostics. HTML/DOCX chunk byte offsets refer to the normalized extracted-text stream, not raw artifact bytes; source hash/version and format-specific locators bind chunks to original content. The local-file adapter resolves within an explicitly supplied root and rejects traversal, escaping links, empty/oversized and changed reads. Retrieval relevance is not evidence qualification. Unsupported/malformed/hostile documents and partial indexing return explicit errors/status. HTTP/API acquisition and richer PDF layout recovery are not implemented. An optional programmatic OCR adapter now renders only pages with empty/failed text extraction through Poppler \`pdftoppm\` and Tesseract, with fixed page/image/text/time bounds, no shell execution, explicit language configuration, and parser identity pinned to the detected tool versions and settings. It is not enabled by default or wired to the HTTP request/API composition; deployments must explicitly configure the adapter and install Poppler plus Tesseract language data. OCR failures remain visible as failed/partial pages, while the exact original PDF bytes remain authoritative. Parser identity includes executable versions, language codes, OCR settings, and an aggregate SHA-256 fingerprint derived from the contents of the selected installed `.traineddata` models. Missing selected model data fails closed. A restricted-container CI integration test executes actual Poppler/Tesseract against a synthetic scanned English/French PDF and verifies extraction and parser identity. This is bounded runtime evidence for that fixture, not proof of broad OCR accuracy or deployment readiness. The adapter subprocess is not self-sandboxing: untrusted documents must be processed in a restricted worker/container before this path is exposed to remote acquisition. OCR text remains untrusted source data and is not scientific validation. The software does not adjudicate rights or permitted use and does not provide legal approval workflows. Patient-data processing is gated separately as stated above.

**Security/operations:** Bound bytes, parse depth/time/resource; treat document text as untrusted; never execute embedded content. Retrieved chunks explicitly carry \`content_trust=untrusted_source_data\` and \`instruction_authority=none\`; prompt-injection-like text remains literal source data and cannot change the runtime capability registry. This establishes the current ingestion/retrieval boundary only; any future LLM consumer must enforce the same separation at prompt construction and tool authorization. Exact dependency and parser-version provenance are part of reproducibility: dependency security updates must preserve historical parser identity on existing records and must not rewrite persisted chunks without an explicit compatibility migration. Preserve declared source-class metadata and acquisition provenance; do not treat declarations as verified content classification or promote patient-specific information into general scientific knowledge. **Acceptance/verification:** Synthetic tests demonstrate exact artifact digests, deterministic PDF page/line chunks, visible empty/partial states, malformed/encrypted/resource failures, SQLite reconstruction, DOCX/HTML structural locators, selected local-file path bounds, lifecycle, and unqualified retrieval. Additional tests verify incremental PDF chunk reconstruction after app recreation, lazy per-version hydration, partial-corpus warnings, and rejection of registered searches while ingestion is incomplete. The source-lineage/lifecycle read now uses one SQLite snapshot to avoid false integrity failures during concurrent version registration. This remains partial implementation evidence: real Poppler/Tesseract execution and language-model fingerprinting are verified only for the synthetic English/French CI fixture; broad OCR accuracy and deployment isolation are not established; binary HTTP/API acquisition, richer complex-layout fidelity, large-corpus memory/performance, long-running resource behavior and the original Phase 5 exit gate remain open. **Dependencies:** A-07, A-11, A-12, A-14, A-15. **Plan/WP:** Phase 5 WP-A06 / TS-V3-A-06; Phase 6 WP-A07; Phase 15.

## TS-V3-A-07 — Evidence Qualification Service

**Purpose/responsibility:** Screen evidence candidates for provenance completeness and source-content integrity while preserving uncertainty about scientific relevance and methodological validity.

**Current implementation:** \`application/evidence_qualification.py\` provides a versioned deterministic screening policy (\`evidence-qualification-policy:1.0.0\`) and method (\`deterministic-evidence-screen:1.0.0\`). It checks required source version/digest/locator fields, compares the evidence digest and locator with the exact source version and chunks in the immutable source registry when `source_id` is supplied, checks supplied UTF-8 text against the declared digest otherwise, rejects missing/non-current/mismatched registry bindings or absent locators, and rejects superseded/retracted evidence. It emits criterion-level \`PASS/FAIL/UNKNOWN\` results with rationales and evidence references. The current policy requires all seven defined criteria to be present; incomplete reports are rejected. Overall results are \`UNQUALIFIED\` on any failure, \`NEEDS_REVIEW\` when unknowns remain, and \`QUALIFIED\` only if every required criterion passes. The runtime exposes this as the partial \`evidence_qualification_screening\` capability with operation \`qualify\`.

**Safety/epistemic boundary:** Proposition relevance and methodological validity deliberately remain \`UNKNOWN\`; method metadata presence is not treated as methodological validity. The current policy therefore does not produce a positive qualification result for a candidate. Lexical retrieval is not used as a relevance verdict. No result establishes scientific truth, causality, clinical relevance or treatment suitability.

**Current limitations:** No source-authority assessment, validated semantic relevance evaluator, methodological appraisal, reproducibility assessment, qualified-professional workflow, or patient-data capability is implemented. Content-hash verification is possible only when the exact UTF-8 source text is supplied; non-text source bytes require a future byte-preserving adapter. A \`NEEDS_REVIEW\` result is not a qualified evidence item and must not authorize clinical use.

**Verification:** Unit tests cover digest match/mismatch, missing provenance, missing source bytes, invalid digest, retracted evidence and limitation validation. API tests verify capability discovery, policy/method version exposure and preservation of semantic/methodological unknowns. Full CI is the verification authority for the latest branch head. **Dependencies:** A-06, A-08, A-15, A-17. **Plan/WP:** Phase 6 WP-A07; Phase 16. **Status:** PARTIAL IMPLEMENTATION — FULL CI VERIFIED; source-authority assessment, proposition relevance and methodological validity remain open.

## TS-V3-A-08 — Claim–Evidence Graph and Assessment Service

**Purpose/responsibility:** Maintain distinct claims, typed evidence relationships, versioned assessments and explicit conflicts; prevent claim self-authentication and prevent structurally invalid or unqualified evidence from being presented as assessment-ready.

**Current implementation:** \`domain/models.py\` defines Claim, Evidence, EvidenceClaimRelationship, EvidenceConflict and Assessment. \`application/assessment_workflow.py\` records evidence-linked assessments supplied by the caller. \`application/evidence_integrity.py\` checks claim/evidence reference integrity, missing and superseded/retracted evidence, conflict references and provenance-field presence. \`application/claim_evidence_readiness.py\` combines these checks with A-07 qualification reports. The \`claim_evidence_readiness_review\` capability resolves each evidence record against its exact registered source ID/version/digest/locator when supplied, and binds each qualification report to the exact claim statement, evidence provenance and explicit evidence-to-registered-source ID mapping. Reports for another proposition, another registered source, another source version/digest/locator, or an incomplete qualification policy are rejected. It returns \`BLOCKED\`, \`NEEDS_REVIEW\` or \`READY_FOR_MANUAL_ASSESSMENT\`, with per-evidence relationship and qualification criteria. It never creates a claim outcome.

**Current limitations:** Readiness is not a scientific assessment. The current A-07 policy leaves semantic relevance and methodological validity unknown, so a positive readiness result is not currently attainable. The service does not infer support or contradiction from source text, resolve conflicts, synthesize claims, or autonomously create assessments. Provenance gaps are reported separately from link status because those metadata fields remain optional in the current model.

**Rules/state:** Assessment may refer only to evidence linked to the claim. All foreign refs must resolve. Corrections append versions. Contradictions are first-class. Unqualified evidence or structural defects block readiness; missing qualification, unresolved unknowns or explicit conflicts require review. No auto-merge or silent overwrite. The current data-class field is caller-declared, not a verified patient-data classifier.

**Acceptance/verification:** Tests cover referential integrity, missing/inactive evidence, conflict-link integrity, provenance completeness, exact source binding, missing/invalid qualification reports, unresolved unknowns and readiness API behavior. **Dependencies:** A-07, A-11, A-12, A-15. **Plan/WP:** WP-4.1 bounded domain package; Phase 6 WP-A08. **Status:** PARTIAL IMPLEMENTATION — FULL CI VERIFIED; semantic relevance, methodological validity and contradiction resolution remain open.

## TS-V3-A-09 — Scientific Reasoning and Synthesis Service

**Purpose/responsibility:** Build evidence-grounded arguments and answer drafts for authorized pharmaceutical/scientific workflows, with claim-level traceability and separate facts, hypotheses, inferences, assumptions, recommendations and unknowns. Patient-specific clinical recommendation generation remains gated by the required safeguards and qualified-professional review.

**Scope/interface/data:** ArgumentGraph has typed claim nodes and supports/qualifies/contradicts/infer edges. Output binds evidence refs, method/model version, assumptions, uncertainty, context, limitations and digest. No model/provider is selected here.

**Rules/failure:** Insufficient/conflicting support yields limited output or NO_CONCLUSION. Never increase certainty through wording. Recommendations are advisory and require a distinct qualified-professional review/final-decision workflow; do not claim validation without evidence. Provider/model failure and truncation are explicit. (Contract reconciliation remains required before implementation.)

**Acceptance/verification:** Synthetic adversarial fixtures, citation coverage, contradiction/uncertainty retention, no-conclusion, scope-boundary and reproducibility checks. **Dependencies:** A-06, A-07, A-08, A-14, A-15, A-17. **Plan/WP:** Phase 9 WP-A09; Phase 16/17. **Status:** Reasoning engine absent; output contract specified; implementation dependency remains.

## TS-V3-A-10 — Experiment, Observation and Failure Service

**Purpose/responsibility:** Record hypotheses, protocols/versions, conditions, observations, deviations, failures, analyses and reviewed learning with lineage. This is recordkeeping, not authority to conduct real-world experiments.

**Scope/interface/data:** Typed Experiment, ProtocolVersion, Condition, Observation, Deviation, Failure, Analysis and Review records carry units, missingness, time, source/method and links.

**Rules/state:** Prediction and observation remain distinct. Corrections append versions. Causal conclusions require evidence/uncertainty. Missing/censored values remain explicit.

**Acceptance/verification:** Round trip/lineage, units, missingness, correction, deviation/failure and recovery scenarios. **Dependencies:** A-03, A-07, A-08, A-11, A-12, A-15. **Plan/WP:** Phase 10 WP-A10; Phase 16. **Status:** No runtime service; specification complete, verification pending.

## TS-V3-A-11 — Artifact and Project Memory Service

**Purpose/responsibility:** Manage canonical artifacts, work items, plans, technical decisions, handoffs, evidence links, versions and reproducible exports.

**Scope/interface/data:** Artifact has stable ID/version/hash/type/owner/current pointer/historical locator. Tasks, decisions and evidence use typed refs. Export manifest lists included artifact versions and hashes.

**Rules/failure:** Append changes; explicit supersedes; never rewrite historical locators. Broken/stale refs surface. Artifact creation, delivery, authoritative registration, approval and acceptance are separate events. Export/read partial failures are explicit.

**Acceptance/verification:** Ref integrity, history, hash/export round trip, dependency impact and corruption detection. **Dependencies:** A-13, A-15, A-17. **Plan/WP:** Phase 10 WP-A11; Phase 20 WP-A20. **Status:** Project records currently files; unified runtime service absent; specification complete, verification pending.

## TS-V3-A-12 — Policy, Identity and Authorization Service

**Purpose/responsibility:** Enforce technical resource-scoped read/write/execute/protected-change grants before actions. It does not decide legal/licensing/professional authority or external governance.

**Scope/interface/data:** Principal, credential reference, resource, action, grant, policy version and AuthorizationDecision (`PERMIT`, `REQUIRE_APPROVAL`, `DENY`, `NOT_AUTHORIZED`) with reason/expiry. Never persist raw secret.

**Rules/failure:** Default deny protected operations. Separate read/write/execute/protected-change. Unknown principal, expired grant, unavailable policy or ambiguous scope denies safely. Revocation precedes subsequent action. Loopback is not identity.

**Enforcement contract:** Every entry point constructs an AuthorizationRequest containing principal ID, authenticated mechanism, operation, resource type/ID, requested capability, request/correlation ID, and policy version. A-12 returns ALLOW or DENY with stable reason code, decision ID, policy version, evaluated scope and expiry. Only an explicit ALLOW for the exact operation and resource permits execution. Missing A-12 implementation, unavailable policy, unknown scope, stale grant or mismatched resource returns DENY. The application records the decision ID in the resulting technical event; ordinary logs contain decision metadata without protected payloads. Current runtime exposes no authenticated principal and therefore must not expose protected operations.

**V3 scope disposition for Catalog L02-S06-C02/C03/C04/C06:** A-12 enforces technical identity, resource-scoped read/write/execute/protected-change permissions, exact operation authorization, technical prerequisites, and user confirmation for supported local actions. It does not decide ownership in law, professional/institutional/legal/ethical/regulatory approval, organizational policy, permitted external purpose, disclosure, transfer, or retention. Those owner-handled matters do not become system fields, workflows, approval gates, or automated decisions. Until an authorized technical principal and policy store exist, protected and external-transfer operations are disabled; loopback is not identity. This is only the technical authorization boundary; it does not establish patient-data readiness, clinical validation, or qualified-professional review. The current runtime has no authenticated principal or authorization service, so patient-data and protected clinical operations remain disabled until those safeguards are implemented and verified.

Trust boundaries are UI/browser to loopback API, API to application, application to adapters, and adapters to local database or explicitly configured provider. Loopback location supplies transport restriction only. Scientific input and imported files are untrusted. Secrets enter only through composition references. The blanket patient-identifiable-input/clinical-recommendation rejection rule in this contract is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; the runtime remains gated pending technical reconciliation.

**Acceptance/verification:** Authorization matrix across read/write/execute/protected-change, resource-scope mismatch, escalation, revocation, policy outage fail-closed, prohibited operation, and secret-redaction cases. **Dependencies:** A-01, A-05, A-11, A-13, A-15, A-17. **Plan/WP:** Phase 14 WP-A12; Phase 19. **Current implementation:** `application/authorization.py` defines typed authorization requests/decisions and an `AuthorizationPort`. `DenyAllAuthorization` is the default application policy. `POST /api/v1/professor/execute` authorizes the exact capability/operation before payload decoding or execution. `POST /api/v1/professor/execute-plan` checks each READY task against its exact capability and operation before any task executes; a denied task prevents the plan from starting. Both return stable deny reasons and decision IDs. Test-only permit doubles are used in API tests; they are not part of runtime composition.

**Current limitations:** No authenticated principal, credential verification, policy store, resource-scoped grants, revocation, approval workflow or durable authorization event is implemented. The default runtime denies every Professor capability execution. Capability discovery and non-executing planning remain available; execute requires an injected real authorization implementation. Legacy assessment and source-registry API routes are not yet connected to this authorization port and remain a local-prototype security gap; no production or patient-data use is permitted.

**Status:** PARTIALLY IMPLEMENTED — FAIL-CLOSED DENY BOUNDARY CI VERIFIED; authenticated identity, scoped grants, revocation and durable authorization events remain open.

## TS-V3-A-13 — Decision and Change-Control Service

**Purpose/responsibility:** Record technical decision status, exact scope, source precedence, supersession, change proposals and impact links. No external governance workflow.

**Scope/interface/data:** Decision binds ID, scope, alternatives, authority evidence, status, effective date, superseded ref and impact refs. Change binds before/after, affected refs, acceptance criteria and verification plan.

**Rules/failure:** Only attributable authority evidence permits APPROVED. Missing/conflicting authority remains unresolved; no baseline changes before disposition. Preserve history and report broken impacts.

**Acceptance/verification:** Authority/scope transitions, supersession, impact completeness and conflict retention tests. **Dependencies:** A-11, A-12, A-15, A-17. **Plan/WP:** Phase 10 WP-A13; Phase 20 WP-A20. **Status:** Controlled documents currently provide records; runtime service absent.

## TS-V3-A-14 — Evaluation, Observability and Quality Service

**Purpose/responsibility:** Measure task quality, latency, errors, provenance completeness and boundary behavior; metrics do not establish truth, calibration or acceptance alone.

**Scope/interface/data:** EvaluationRun binds case/dataset hash, environment, metric definition/version, numerator/denominator, observed result, threshold source, limitations and report hash. Synthetic data is mandatory for development, demonstrations, tests, benchmarks, and other non-production evaluation. Any future production evaluation using patient-specific data requires the A-12 safeguards and strict separation from synthetic data and general scientific knowledge. Keep retrieval relevance, evidence quality, model confidence and scientific evaluation separate.

**Rules/failure:** Criteria precede run. Missing denominator/incomplete run invalidates metric. Threshold changes require versioned rationale. Separate evaluation from operational telemetry.

**Acceptance/verification:** Repeated synthetic fixtures, metric arithmetic, negative controls, boundary checks, report hash and reproduction. **Dependencies:** A-07..A-10, A-15, A-17. **Plan/WP:** Phase 16 WP-A14; Phases 17/18. **Status:** Evaluation service absent; specification complete, verification pending.

## TS-V3-A-15 — Audit, Provenance and Reproducibility Service

**Purpose/responsibility:** Append tamper-evident technical lineage for material source, computation, assessment and task events. Not legal audit or approval.

**Scope/interface/data:** Event contains ID, monotonic sequence, UTC time, technical actor ID, prior hash, canonical payload hash, source/input/output refs, method/config version and authorization decision ref.

**Rules/failure:** Canonical serialization; append-only; corrections are successor events. Hash/sequence gaps cause integrity failure and block dependent claims. Operational JSON logs do not satisfy this contract.

**Acceptance/verification:** Tamper detection, continuity, concurrent append, reconstruction, failure injection, export verification and redaction. **Dependencies:** A-06..A-14, A-17. **Plan/WP:** Phase 16 WP-A15; Phase 19 WP-A19. **Status:** WP-4.3 has bounded provenance fields only; durable event service absent.

## TS-V3-A-16 — Pharmaceutical Lifecycle Capability Pack

**Purpose/responsibility:** Provide versioned domain templates and schemas for approved pharmaceutical lifecycle contexts, including advisory clinical-support contexts only after the required technical safeguards and qualified-professional review are active.

**Scope/interface/data:** Pack has stable ID/version, stage, domain terms, entity schemas, allowed pharmaceutical operations within the approved V3 scope, source/evidence refs, limitations and prerequisites; patient-specific clinical operations remain disabled until their technical safeguards and qualified-professional review are verified. Unknown stage or missing knowledge returns explicit unavailable/blocked. No fabricated default.

**Rules/boundary:** The former prohibition on clinical recommendations is superseded by `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001`; any future pack must preserve advisory output/professional review and must not assert clinical or regulated validation without evidence. Pack content is versioned and traced using existing accepted depth; new semantic atomization is not part of this task. Contract reconciliation remains required before implementation.

**Acceptance/verification:** Schema and qualified domain-specialist assessment per pack where scientifically material; qualified-healthcare-professional review for clinical outputs; cross-stage consistency, synthetic scenarios, missing-prerequisite and output-boundary tests. No independent project-reviewer assignment or sign-off gate. **Dependencies:** A-03, A-06..A-09, A-12, A-14, A-15. **Plan/WP:** Phase 11 WP-A16; Phase 18. **Status:** No pack exists; format specified, content/verification future.

## TS-V3-A-17 — Verification and Validation Harness

**Purpose/responsibility:** Run unit, contract, integration, migration, security, scientific-semantic, end-to-end and regression checks with evidence linked to specifications/tasks.

**Scope/interface/data:** TestCase binds test ID, spec/task refs, setup, synthetic fixture hash, action, expected/actual, environment, build hash, status, evidence URI, and optional primary-assessor identity/rationale. Independent reviewer assignment or sign-off is not required.

**Rules/failure:** PASS/FAIL/SKIPPED/BLOCKED distinct. Missing mandatory evidence cannot pass. A rerun creates a new record. Environment failure/timeouts/flaky outcomes remain partial/blocked.

**Acceptance/verification:** Known pass/fail fixtures, manifest validation, reproducible rerun, hash checks and orphan coverage. **Dependencies:** A-11, A-13, A-15. **Plan/WP:** Phase 3 WP-A17 and all phases; consolidated evidence in Phases 16–22. **Status:** Existing tests/tooling are partial; integrated evidence harness not complete.
