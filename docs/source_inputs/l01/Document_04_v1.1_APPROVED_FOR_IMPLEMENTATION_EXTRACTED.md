<!-- Extracted text snapshot from the user's Library file 04_Architecture_v1.1_APPROVED_FOR_IMPLEMENTATION.docx. This is not the original DOCX byte stream. Use as source context only. -->

# Document 04 v1.1 — extracted source text

<PARSED TEXT FOR PAGE: 1 / 52>
                  PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION




                                           DOCUMENT 04

                           ARCHITECTURE
         Architecture, Engineering Decisions, and Technical Specifications


v1.1 — APPROVED FOR IMPLEMENTATION; OWNER-APPROVED CANONICAL BASELINE, effective 2026-10-23;
   supersedes Architecture v1.0 for current project use. The earlier v1.0 baseline is retained as historical
 approval evidence. This approval authorizes implementation of the architecture within its stated scope; it
   does not claim implementation completion or bypass action-specific permissions and protected-control
                                                    boundaries.

                    Pharmaceutical Expert System / Pharmaceutical Professor System /
                         Molecule-to-Market Pharmaceutical Intelligence Platform


Revision: v1.1 APPROVED CONTROLLED BASELINE (carries forward the previously approved v1.0 substantive
 baseline; overall quality target 6/10; ADR-TECH-005 and ADR-TECH-007 qualitative design ambition 7–8/10;
            cross-document propagation approved; implementation evidence remains separate)




                                 Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 2 / 52>
                     PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION


Document Control
Field                                                          Value
Canonical document                                             04 — Architecture, Engineering Decisions, and Technical
                                                               Specifications
Version                                                        v1.1
Status                                                         APPROVED FOR IMPLEMENTATION
Authority                                                      Approved for implementation under owner
                                                               authority, within the approved document scope
Owner-approved inputs                                          Document 02 rev15.7 and Document 03 Catalog V2
                                                               v1.0; owner-approved controlling sources as stated
                                                               in project control
Scope                                                          Practical target architecture, engineering decision proposals,
                                                               implementation approach, and traceability
Explicit non-claim                                             This document does not prove code exists, tests pass,
                                                               deployment is configured, regulatory compliance is achieved,
                                                               or permissions are externally configured.
Change rule                                                    Approved implementation baseline; changes require
                                                               the applicable controlled change process and do not
                                                               silently amend Documents 02 or 03.



Status language used in this document
Label                                                          Meaning
OWNER-APPROVED INPUT                                           The source idea or clause is approved by the owner; its
                                                               specific technical realization may still require review.
APPROVED IMPLEMENTATION DESIGN                                 An architectural implementation approach
                                                               approved for implementation by this baseline;
                                                               individual changes remain subject to task-specific
                                                               authorization and required verification.
DEFERRED                                                       Explicitly postponed by the owner until Documents 04–09
                                                               have been written and approved.
UNVERIFIED                                                     No direct evidence in this architecture baselineing
                                                               operation establishes implementation or runtime
                                                               behavior.
PASS / FAIL                                                    Reserved for checks with recorded criteria and evidence;
                                                               never inferred from documentation alone.




Executive Summary
The Pharmaceutical Professor is designed as an evidence-centered, multidisciplinary intelligence platform
spanning the molecule-to-market lifecycle and supporting scientific, engineering, data, software, project, and
decision workflows. The platform must be more than a conversational interface: it should help define
problems, plan bounded work, retrieve and qualify evidence, reason transparently, execute authorized tools,
evaluate results, correct errors, and deliver reproducible artifacts.

The architecture retains three primary planes plus cross-cutting integrity and governance: (1)
cognitive/orchestration services coordinate task planning, model/provider selection, retrieval strategy, tools,
and evaluation; (2) scientific memory preserves source artifacts, claims, evidence, relationships, assessments,
contradictions, experiments, observations, and failures; (3) project/control memory preserves requirements,
                                    Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 3 / 52>
                    PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

decisions, permissions, work state, gates, approvals, execution records, and handoffs; and (4) integrity
controls enforce provenance, uncertainty, versioning, authorization, validation, auditability, and change
control across all planes. The target is quality level 6/10: strong scientific reasoning and reproducibility with
adaptive retrieval, multi-provider model access, deliberate evaluation, and reliable task execution, without
assuming every workflow needs frontier-priced models or maximal infrastructure.

The most important epistemic invariant is that retrieval relevance is not evidence quality; evidence quality is
not claim support; claim support is not claim confidence; model confidence or multi-agent consensus is not
scientific confidence. The architecture therefore separates retrieval hits, evidence candidates, qualified
evidence, evidence relationships, claims, assessments, reasoning, and answers as distinct records and
transitions.

ADR-ORCH-001 provides the accepted direction for domain-agnostic, complexity-aware orchestration. This
v1.1 architecture baseline is approved for implementation within its stated scope, beginning with a fixed
configurable route and measured baselines before adaptive routing. Action-specific authorization, security
controls, and verification remain mandatory.

The full clause-level traceability CSV contains 174 rows from the approved Catalog v0.9 matrix. The owner
explicitly confirmed independent human review and approval of all 174 clause-to-component mappings.
Document 02 rev15.6 candidate records that direction; Document 02 rev15.6 was released as the controlled
baseline on 2026-10-21. Implementation, tests, runtime configuration, and acceptance remain separate.
Implementation, tests, runtime configuration, and acceptance remain separate and are not implied by
mapping approval.



1. Target Quality Level and Redesign Principles
Owner-directed target: overall quality target 6/10; ADR-TECH-005 and ADR-TECH-007 have a higher design
ambition of approximately 7–8/10. This is a capability target, not a calibrated monetary budget or a promise
that quality can be reduced to one scalar. The earlier cost curve was illustrative only; its multipliers must not
be used as a procurement estimate.

The level-6 design favors measurable scientific quality and dependable workflows over minimum
implementation cost, while avoiding blanket use of the most expensive model or infrastructure for every
operation. The architecture should spend additional resources when evidence shows a meaningful
improvement in correctness, completeness, reproducibility, safety, or decision usefulness.

Required design characteristics
   ADR-TECH-005 — quality-first adaptive method selection: interpret and decompose each request, then
    select or combine the most effective eligible methods for that task. Supported methods may include
    lexical, semantic/vector, hybrid, metadata-filtered, structured-query, and graph-oriented retrieval, plus
    terminology expansion, fusion, reranking, and contradiction/source-diversity checks where useful.
    Method choice must be driven primarily by task correctness, evidence coverage, scientific support,
    robustness, and measured quality; latency, privacy, reliability, resource use, and cost are additional
    constraints and optimization dimensions, not default reasons to sacrifice required quality. Benchmark
    methods and combinations by task class; replace or add methods when evidence shows improvement. Do
    not assume one method is universally best.
   Quality-tiered, provider-independent model routing: maintain an extensible pool of compatible API
    providers, endpoints, and models. The owner must be able to integrate and select any technically
    compatible provider judged suitable, including custom-compatible endpoints, without a mandatory
                                   Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 4 / 52>
                    PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

    vendor allowlist or core-domain-code rewrite. Route by task difficulty, modality, context needs, tool
    capability, measured task quality, reliability, privacy/security constraints, and task impact; use latency
    and cost as optimization dimensions after quality and policy eligibility are satisfied. Preserve provider-
    specific capabilities, errors, limits, and provenance; escalate or seek independent review when
    uncertainty or impact warrants it.
   Evidence-first scientific reasoning: separate retrieved passages, candidate evidence, qualified evidence,
    claims, assessments, and conclusions; preserve source/version lineage, contradictory findings,
    uncertainty, and limits of applicability.
   Evaluation as a first-class subsystem: versioned pharmaceutical benchmark tasks, expert-authored
    reference expectations where available, citation/claim support checks, regression testing, adversarial
    tests, and error analysis. Model/provider or retrieval changes require evaluation before promotion.
   Reliable execution: durable task state, bounded retries, idempotency where feasible, checkpoint/resume
    for long work, explicit failure and partial-result reporting, and recovery tests.
   Interoperability without false uniformity: adapter contracts standardize common operations while
    exposing provider-specific features, limits, errors, and provenance instead of hiding material differences.
   Progressive operational maturity: strong local development and reproducibility first, with modular
    interfaces that allow workers, indexes, storage, and services to scale independently when measured needs
    justify it.

Quality allocation rule
Select the method or configuration that best meets the task’s required quality and evidence
standard. Cost is an explicit constraint and optimization dimension, but must not override
approved scientific-quality requirements. For high-impact scientific synthesis, prioritize
evidence coverage, source quality, citation validity, contradiction handling, uncertainty
characterization, and independent checking over raw response speed or lowest price. For
routine formatting and deterministic data handling, simpler methods are appropriate when
they meet the required standard. Benchmark thresholds, routing policy, and escalation rules
remain proposed until approved and measured.

Standing owner requirements (binding design inputs; implementation unverified)
ADR-TECH-005 — Most effective method: the system must select and, where beneficial, combine the most
effective eligible methods for the task. It must not hard-code lexical-only, vector-only, or always-on hybrid
retrieval as universally optimal. Selection and combination should be evaluated using representative task sets
and multiple measures, including answer/claim support, evidence coverage, retrieval quality, contradiction
handling, robustness, latency, and cost. Quality requirements take precedence over cost optimization.

ADR-TECH-007 — Provider/API independence: the architecture must not force the owner to use one API
provider. New compatible providers and APIs should be integrable through documented adapters/contracts
and configuration; provider/model/endpoint selection may vary by task or capability. Support custom
endpoints and provider-specific features where technically feasible. Avoid mandatory vendor allowlists and
direct provider coupling in domain logic. “Any provider” means no intentional architectural vendor lock-in; it
does not mean every API is plug-and-play without an adapter, credentials, compatibility checks, or security
review.




                                   Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 5 / 52>
                    PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

Decision boundary: these two owner requirements are standing architecture inputs. Their inclusion does not
claim that adapters, dynamic routing, or adaptive retrieval are implemented, benchmarked, or verified. The
technical design remains subject to the project’s controlled decision and implementation process.

Use the least expensive configuration that meets the approved quality threshold for a given task, not the least
expensive configuration regardless of quality. For high-impact scientific synthesis, prioritize evidence
coverage, source quality, citation validity, contradiction handling, and independent checking over raw
response speed. For routine formatting or deterministic data handling, use simpler methods. Any routing
thresholds and escalation rules remain proposed until benchmarked.



1. Purpose, Scope, and Design Method
Purpose: define the target system architecture, key engineering boundaries, proposed component contracts,
data semantics, execution model, security and governance controls, and staged implementation plan. This
document is intended to be actionable enough to guide later implementation planning while remaining
explicit about decisions still needing owner review.

1.1 In scope
   The complete conceptual platform from early molecule hypothesis through discovery, preclinical
    development, formulation, analytical development, CMC/manufacturing, clinical development, regulatory
    affairs, market access/commercialization, pharmacoeconomics, and post-market surveillance.
   Domain-agnostic task orchestration, complexity-aware planning and routing, controlled tool execution,
    validation, and synthesis.
   Evidence acquisition, source/document/version management, retrieval, evidence qualification, claims,
    evidence relationships, assessment history, contradictions, uncertainty, experimental records, and
    reproducibility.
   Project control plane: decisions, requirements, authority, access, work packages, gates, approvals,
    execution records, change history, handoffs, and evidence registry.
   Human review, high-impact decision boundaries, safety, privacy/security, observability, evaluation,
    deployment concepts, interfaces, and phased implementation.
Owner-directed requirements applied in this architecture baseline: (1) a target architecture quality level of
6/10; (2) multi-provider API interoperability without a single-vendor restriction; and (3) adaptive, evaluation-
driven retrieval that selects and combines the most effective eligible methods for each task. These are design
requirements, not claims of implementation or verified performance.

1.2 Out of scope for this architecture baseline
   Declaring the platform compliant with GxP, 21 CFR Part 11, GDPR, the EU AI Act, or any other regime.
    Applicability requires jurisdiction-, intended-use-, data-, and process-specific assessment.
   Authorizing autonomous real-world actions, clinical decisions, regulatory submissions, laboratory
    procedures, manufacturing release, spending, production deployments, or protected-resource changes.
   Selecting a mandatory cloud provider, model vendor, vector database, graph database, orchestration
    framework, or deployment topology before requirements and comparative evaluation.
   Claiming the historical repository or any uploaded code archive has been inspected as the live, current
    implementation state.
   Closing the owner-deferred disposition review, exact downstream ID assignment, acceptance
    criteria/evidence-location definition, or Documents 04–09 reconciliation gate.


                                   Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 6 / 52>
                    PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

1.3 Source and inference discipline
Source-derived: the project identity, full lifecycle scope, owner authority boundaries, source/status
precedence, evidence semantics, and accepted orchestration direction are drawn from the current project
materials and approved Catalog. External research informs design patterns but does not become project
policy automatically. Proposed: specific component boundaries, schemas, API shapes, deployment choices,
SLO candidates, and implementation sequencing in this architecture baseline. Where source documents are
historical or contradictory, they are retained as historical context and not silently promoted above the current
controlled baseline.

1.4 Source comparison and limitations
The governing source comparison is explicitly Document 01 — Complete Project History; Document 02 —
Professor Architecture Topics and Decisions Register rev15.7; and Document 03 — Project Catalog V2 v1.0,
approved by the owner. These are Documents 01, 02, and 03—not version labels 0.1, 0.2, and 0.3. Document 01
supplies historical evolution and reported prior states, not proof of current implementation. Document 02
supplies controlled decisions, authority/status rules, unresolved items, and the accepted direction of ADR-
ORCH-001; it does not grant blanket implementation authorization. Document 03 supplies the approved
conceptual baseline. Where the three differ, preserve the conflict and apply the question-specific source
precedence in Document 02; do not silently resolve historical implementation discrepancies. The clause-level
matrix is a proposed engineering interpretation, not an amendment to or reinterpretation of the approved
Catalog. Every architecture realization remains proposed until separately reviewed and approved. The owner-
directed quality target is level 6/10; it changes the design objective but does not automatically approve each
technology choice. Documents 01, 02 rev15.5, and 03 v0.9 were inspected for this revision; current
repository/runtime state, permissions, tests, and compliance were not independently verified.

Source group                          Use in this architecture baseline               Limit / treatment

Document 02 rev15.7 and               Current controlling governance                  Document 04 v1.1 is approved for
Document 03 v1.0 approved             and conceptual baseline; 174-                   implementation within its stated
controlling sources                   clause matrix used for                          scope; action-specific
                                      traceability.                                   authorization, security controls,
                                                                                      and verification remain
                                                                                      applicable.
Document 01; current                  Document 01 is used as historical               Document 01 is not live
Document 02 rev15.7 and               reconstruction; Documents 02                    implementation evidence.
Document 03 v1.0; earlier drafts      rev15.7 and 03 v1.0 are current                 Superseded drafts do not override
and prior Catalog revisions           controlling sources. Earlier                    current approved sources.
                                      revisions are retained for                      Historical conflicts remain
                                      historical evolution and                        explicit; current
                                      provenance.                                     repository/runtime state,
                                                                                      permissions, and test execution
                                                                                      are not verified by these
                                                                                      documents.
Roadmap, philosophy,                  Used to derive lifecycle,                       These include historical state and
execution plan, improvements,         engineering workflow, gate                      plans; they do not prove present
project memory update,                discipline, evidence semantics,                 repository behavior.
runtime notes                         and control-plane requirements.
ADR-ORCH-001 / Domain-                Accepted direction; staged                      Implementation proceeds under
Agnostic Orchestration decision       practical design elaborated here.               this approved architecture and
                                                                                      applicable task-specific
                                                                                      authorization; ADR does not
                                   Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 7 / 52>
                       PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

                                                                                            bypass security controls.
Code ZIP and engineering-                   Recognized as historical artifacts              Not used to claim live repository
record archives                             in the package inventory.                       status or implementation
                                                                                            completeness.
External references listed in               Used as inspiration and                         Not project approvals; regulatory
Section 20                                  risk/design context.                            applicability requires specialist
                                                                                            assessment.



1.5 Source lineage and conflict treatment
Document 01 is used to understand how the project evolved, including reported implementation history,
earlier architecture, migration discrepancies, governance concerns, and historical blockers. Historical claims
are not treated as present-tense implementation facts. Document 02 rev15.7 governs current decision/status
vocabulary, authority boundaries, source precedence, mandatory traceability, owner decisions, and the
accepted direction—but not blanket implementation authorization—of ADR-ORCH-001. Document 03 v1.0 is
the fully owner-approved conceptual baseline. Approval of Document 03 does not approve every technical
realization proposed here. If a historical record and current controlled source conflict, record the conflict and
its scope; do not use chronology alone as a resolution rule.



2. Architectural Drivers and Invariants
Driver / invariant                                                  Architectural consequence
End-to-end pharmaceutical lifecycle                                 Domain capability modules must cover molecule-to-market
                                                                    activities without hard-coding all logic into the orchestration
                                                                    core.
Evidence-centered scientific work                                   Every material scientific claim in a research deliverable
                                                                    should link to its evidence, source version, applicability,
                                                                    limitations, and assessment context.
Epistemic separation                                                Retrieval scores, source classification, evidence quality,
                                                                    relationship strength, assessment confidence, and model
                                                                    confidence are different types with different semantics.
History plus current projection                                     Decisions, assessments, experiments, execution events, and
                                                                    approvals are append-only/versioned; current-state views are
                                                                    derived projections and can be rebuilt.
Bounded autonomy                                                    The system may plan and execute only within explicit grants,
                                                                    allowed tools, risk policies, and scope; no privilege escalation
                                                                    or self-approval.
Provider independence                                               Durable data, workflows, task state, and rules must not
                                                                    depend on a specific model or vendor.
Incremental delivery                                                Build orchestration alongside the platform; no giant
                                                                    prerequisite orchestration project before other authorized
                                                                    work can proceed.
Reproducibility                                                     Capture versions of sources, prompts/templates where
                                                                    allowed, models, tools, parameters, code, datasets, and
                                                                    environment needed to explain a result.
Governance as an executable control plane                           Authority, decision state, permissions, work gates, approvals,
                                                                    and evidence must be machine-readable and enforced at
                                                                    boundaries.
Scientific and operational uncertainty                              Missing evidence remains missing; contradictions are
                                                                    preserved; unassessed is a valid state; hypotheses are not
                                                                    facts.




                                         Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 8 / 52>
                PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

2.1 Architecture decision method and alternatives
Decision area        Proposed baseline         Alternatives                 Why baseline is        Revisit trigger /
                                               considered                   proposed               approval
Application          Modular monolith          Microservices from           Reduces                Revisit when
decomposition        with explicit             inception; plugin-           operational burden     measured scaling,
                     internal contracts        heavy distributed            while preserving       independent
                     for initial delivery.     runtime.                     boundaries and         release, isolation,
                                                                            later extraction       or reliability needs
                                                                            paths.                 justify distributed
                                                                                                   deployment; owner
                                                                                                   approval for
                                                                                                   material
                                                                                                   architecture
                                                                                                   change.
Primary system of    Relational                Document-only                Supports               Revisit after
record               transactional store       storage; graph               constraints,           representative
                     for authoritative         database as                  transactions, joins,   workload,
                     entities and              primary store;               and auditable          retention,
                     workflow state;           event sourcing for           relationships          concurrency,
                     object store for          all state.                   without making         recovery, and
                     immutable                                              derived search         query benchmarks.
                     source/artifact                                        indexes
                     bytes.                                                 authoritative.
Adaptive retrieval   Adaptive,                 Vector-only;                 Selects the most       Benchmark
                     pluggable retrieval       lexical-only;                effective method       retrieval methods
                     and routing across        manually curated             per task, supports     and routing
                     lexical,                  search only.                 exact and semantic     policies for task-
                     semantic/vector,                                       discovery, and         specific
                     hybrid, structured-                                    avoids dependence      recall/precision,
                     query, metadata-                                       on one retrieval       citation
                     filter, and graph                                      mode; quality is       correctness,
                     methods as                                             established            contradictions,
                     available; optional                                    through                source coverage,
                     reranking. Scores                                      comparative            language, latency,
                     remain relevance                                       evaluation.            cost, robustness,
                     signals only.                                                                 and failure/fallback
                                                                                                   behavior before
                                                                                                   fixing engines or
                                                                                                   thresholds.
Audit history        Append-only               Mutable logs only;           Makes history and      Security/regulatory
                     domain events and         full event sourcing;         causality              threat model may
                     versioned records         external                     inspectable while      require external
                     for consequential         immutable ledger.            limiting               WORM storage,
                     changes; no claim                                      implementation         signing, retention
                     of tamper-proofing                                     complexity.            controls, or
                     without external                                                              independent audit
                     controls.                                                                     service.
Orchestration        Shared task               One fixed model              Matches ADR-           Provider/runtime
                     contract and              path; autonomous             ORCH-001 while         choice follows
                     bounded state             agent swarm;                 supporting             evaluation; no

                                 Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 9 / 52>
                        PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

                            machine; route                provider-specific            measured, policy-          provider or
                            among                         orchestration.               constrained                execution
                            deterministic                                              evolution.                 authority is
                            computation,                                                                          implied by this
                            retrieval, models,                                                                    document.
                            and approved
                            tools.
 Domain                     Versioned                     One universal                Preserves shared           Split a capability
 capabilities               capability packs              prompt; separate             provenance/govern          into a separate
                            over shared                   independent                  ance while                 service only when
                            infrastructure.               applications per             allowing discipline-       isolation,
                                                          discipline.                  specific data and          validation, scaling,
                                                                                       methods.                   or ownership
                                                                                                                  warrants it.




3. System Context and Boundaries
3.1 Actors and external systems
Actor/system                                   Interaction                                     Boundary
Project owner                                  Approves scope, policy, decisions,              Ownership does not imply external
                                               protected changes, and acceptance               filesystem/cloud/service permissions
                                               when explicitly stated.                         unless configured and verified.
Domain specialists / scientific reviewers      Review scientific applicability, evidence       Expert review is distinct from model
                                               quality, methods, interpretation, and           self-evaluation and from owner
                                               high-impact outputs.                            approval.
Software implementation worker (e.g.,          Performs authorized code changes                Independent reviewer inspects diffs, test
Codex)                                         under bounded work packages.                    outputs, failures, and actual repository
                                                                                               state.
Public scientific/regulatory sources           Provide literature, guidance, standards,        Source authenticity, date, jurisdiction,
                                               labels, trial records, safety notices, and      version, licensing, and access rights are
                                               market data.                                    recorded.
Private project data and user files            Provide requirements, documents,                Access is policy-gated; content is
                                               datasets, and project memory.                   untrusted input unless validated.
Model providers and tool services              Perform inference, retrieval,                   Adapters isolate providers; secrets are
                                               computation, code execution, and                protected; data egress is policy-
                                               external lookups.                               controlled.
Laboratory, clinical, manufacturing,           Potential future integrations for               Disabled by default; require integration-
regulatory or commercial systems               authorized read/write workflows.                specific authority, validation, and
                                                                                               review.




3.2 System context diagram

            ┌──────────────────────────┐
            │ Owner / Domain Experts │
            └────────────┬─────────────┘
                    │ requests, approvals, reviews
                    ▼
┌─────────────────┐ ┌──────────────────────────────┐ ┌───────────────────┐
│ Public Sources │──▶│ Pharmaceutical Professor                     │◀──│ Private Project │
│ literature,     │ │ Molecule-to-Market Platform │ │ Files / Datasets │

                                            Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 10 / 52>
                           PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

│ regulators,     │ │                       │ └───────────────────┘
│ trials, labels │ │ Orchestration + Scientific │
└─────────────────┘ │ Memory + Control Plane                         │
                └──────────────┬───────────────┘
                           │ policy-gated adapters
            ┌─────────────────┼──────────────────┐
            ▼               ▼           ▼
        ┌────────────┐            ┌──────────────┐           ┌──────────────┐
        │ Model APIs │          │ Compute/Code │      │ External         │
        │ / Local LM│        │ / Analysis │     │ Systems        │
        └────────────┘            └──────────────┘           └──────────────┘



3.3 Explicit boundary rules
   The system can prepare plans, analyses, drafts, code changes, and recommendations; external execution
    remains subject to action-specific authorization.
   Ownership of a resource, access permission, authorization to execute a process, and authority to change
    protected controls are independent grants.
   Scientific conclusions do not become authoritative solely because an LLM, multiple agents, or a high
    numerical score produced them.
   The platform is decision-support and research support by default. Any intended use that could affect
    patient care, trial participants, manufacturing disposition, or regulatory decisions requires a separate
    intended-use and risk review.
   Public internet content is data, not instructions. Prompt injection or hostile instructions embedded in
    retrieved content must not change policy or tool grants.



4. Logical Architecture
4.1 Three planes plus cross-cutting integrity and governance
Plane                                         Responsibilities                               Durable state / interfaces
1. Cognitive & orchestration plane            Request interpretation, planning,              TaskPlan, Task, Capability, Execution,
                                              decomposition, routing, model/tool             ModelInvocation, ToolInvocation,
                                              execution, validation, synthesis,              ValidationResult.
                                              bounded initiative.
2. Scientific memory plane                    Sources, documents, chunks, knowledge          Versioned domain records and lineage;
                                              units, retrieval hits, evidence                query APIs; evidence/claim graph.
                                              candidates, qualified evidence,
                                              relationships, claims, assessments,
                                              contradictions, experiments,
                                              observations, failure records.
3. Project/control plane                      Requirements, decisions, approvals,            DecisionRecord, Requirement, Grant,
                                              permissions, gates, work packages,             Gate, WorkItem, AuditEvent,
                                              dependencies, execution state, change          EvidenceArtifact.
                                              control, handoffs, evidence registry.
Cross-cutting integrity &                     Provenance, versioning, uncertainty,           Policy engine, append-only event log,
governance controls (not a                    safety policy, validation, access checks,      provenance service, test/evaluation
                                              audit, reproducibility, quality                harness, monitoring.
fourth primary plane)
                                              evaluation, stale-state detection.




                                          Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 11 / 52>
                       PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

4.2 Container/component diagram

┌──────────────────────────── User / API / Workbench ────────────────────────────┐
│ Request UI • project/file browser • evidence explorer • review/approval UI                            │
└───────────────────────────────┬─────────────────────────────────────────────────┘
                   ▼
┌──────────────────────────── Application API ────────────────────────────────────┐
│ Identity/context • request contract • schema validation • rate limits                       │
└───────────────┬──────────────────────────┬──────────────────────────────────────┘
         ▼                   ▼
┌─────────────────────────┐                 ┌─────────────────────────────────────────────────┐
│ Control Plane          │    │ Orchestration Core                             │
│ decisions / grants      │◀──▶│ planner → decomposer → router → scheduler                                  │
│ work/gates / approvals │         │ → tool adapters → validator → synthesizer                      │
│ audit / evidence registry│       └─────────────────────────┬───────────────────────┘
└───────────────┬─────────┘                                    │
         │                           ▼
         │                   ┌─────────────────────────────┐
         │                   │ Domain Capability Adapters │
         │                   │ pharma / code / data / trial│
         │                   │ regulatory / economics           │
         │                   └──────────────┬──────────────┘
         ▼                            ▼
┌────────────────────────── Scientific Memory & Evidence Services ────────────────┐
│ Source/Document Registry • Ingestion • Hybrid Retrieval • Qualification                           │
│ Claim/Evidence Graph • Assessments • Contradictions • Experiments/Observations │
└───────────────────────────────┬─────────────────────────────────────────────────┘
                   ▼
┌──────────────────────────── Persistence & Infrastructure ──────────────────────┐
│ Relational store • object/file store • lexical index • vector index (optional) │
│ event/audit log • cache (non-authoritative) • metrics/traces • secret manager │
└─────────────────────────────────────────────────────────────────────────────────┘



4.3 Component responsibilities and contracts
Component                                                            Practical design and implementation responsibility
A-01 Request & Interaction Gateway                                   Validate request schema, identify intent/deliverable, collect
                                                                     constraints, bind user/project context, create a durable
                                                                     request ID, and reject malformed or unauthorized actions.
A-02 User Workbench & Result Renderer                                Present plans, evidence-backed answers, citations,
                                                                     uncertainty, conflicts, assumptions, downloadable artifacts,
                                                                     approval requests, and execution history.
A-03 Domain Capability Registry                                      Register versioned capabilities by domain, allowed operations,
                                                                     inputs/outputs, risk tier, required evidence, tool dependencies,
                                                                     validation rules, and required reviewers.
A-04 Task Planner & Decomposer                                       Create a DAG of bounded tasks with objective, scope,
                                                                     dependencies, outputs, cost/quality/risk estimates, acceptance
                                                                     checks, and stop conditions.
A-05 Model/Tool Router & Execution Scheduler                         Choose the least costly eligible route that satisfies task


                                          Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 12 / 52>
                       PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

                                                                    thresholds; initially support fixed configurable routing; later
                                                                    enable measured dynamic routing. Apply retries, timeouts,
                                                                    concurrency limits, cancellation, and escalation.
A-06 Source, Document & Retrieval Services                          Ingest permitted sources; preserve raw
                                                                    artifact/version/hash and metadata; parse into
                                                                    stable chunks; maintain replaceable lexical, vector,
                                                                    structured, and other supported indexes; route
                                                                    queries to one or more methods;
                                                                    fuse/rerank/deduplicate where useful; log
                                                                    method/config and keep relevance scores distinct
                                                                    from evidence qualification.
A-07 Evidence Qualification Service                                 Convert EvidenceCandidate to Evidence only after explicit
                                                                    qualification of origin, integrity, context, relevance to
                                                                    proposition, methodology, limitations, and reviewer/method
                                                                    requirements.
A-08 Claim–Evidence Graph & Assessment Service                      Represent claims independently from evidence; model typed
                                                                    relationships; create versioned assessments; preserve
                                                                    contradictory and qualifying evidence; prevent claim self-
                                                                    authentication.
A-09 Scientific Reasoning & Synthesis Service                       Construct an argument from qualified evidence and
                                                                    assessments; label facts, hypotheses, inferences, assumptions,
                                                                    recommendations, and unknowns; generate answer drafts
                                                                    with claim-level traceability.
A-10 Experiment, Observation & Failure Service                      Record hypothesis, protocol/version, materials/conditions,
                                                                    observation, units, provenance, failures, deviations, analysis,
                                                                    and relation to prior assessments; support future
                                                                    experimental learning with human review.
A-11 Artifact & Project Memory Service                              Manage canonical documents, work items, generated artifacts,
                                                                    versioned plans, project decisions, handoffs, evidence links,
                                                                    and reproducible exports.
A-12 Policy, Identity & Authorization Service                       Enforce resource-scoped grants for
                                                                    read/write/execute/protected-change; evaluate actor, action,
                                                                    resource, environment, risk tier, expiration, and approval
                                                                    requirements.
A-13 Decision & Change-Control Service                              Maintain decision status, source precedence, approval scope,
                                                                    supersession, change proposals, affected-document analysis,
                                                                    and controlled propagation records.
A-14 Evaluation, Observability & Quality Service                    Collect task metrics, model/tool costs, latency, errors,
                                                                    retrieval/claim metrics, safety events, and evaluation results;
                                                                    distinguish test results from production telemetry.
A-15 Audit, Provenance & Reproducibility Service                    Append-only events for material actions and state changes;
                                                                    preserve actor, time, versions, inputs, outputs, source lineage,
                                                                    policy decision, and artifact hashes.
A-16 Pharmaceutical Lifecycle Capability Pack                       Provide templates and domain-specific schemas for discovery,
                                                                    preclinical, formulation/biopharmaceutics, analytical/CMC,
                                                                    clinical, regulatory, market access, pharmacoeconomics,
                                                                    safety, and post-market work.
A-17 Verification & Validation Harness                              Run unit, contract, integration, migration, security, scientific-
                                                                    semantic, end-to-end, and regression tests; attach results to
                                                                    requirements and controlled evidence records.




4.4 Normative component contracts (proposed)
 Contract                  Inputs                      Outputs / durable            Reject / failure          Primary
                                                       effects                      behavior                  components
 Task Intake               Actor, request,             Canonical                    Reject malformed          A-01, A-02, A-12
 Contract                  intended output,            TaskRequest with             requests; request
                           project context,            request ID,                  clarification for
                                         Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 13 / 52>
                   PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

                      constraints,              requester,                   material
                      sensitivity and           timestamps, scope,           ambiguity; never
                      intended-use              declared                     infer grants from
                      declaration.              constraints, and             role labels alone.
                                                ambiguity flags.
Plan Contract         TaskRequest,              Versioned Plan               Plan remains non-      A-03, A-04, A-12
                      known                     with DAG, subtask            executable until
                      dependencies,             contracts, route             policy preflight
                      capability registry,      constraints,                 succeeds; plans are
                      source/evidence           budgets, stop                versioned, not
                      needs, risk               conditions, and              silently mutated.
                      assessment.               proposed approval
                                                gates.
Authorization         Principal, resource,      ALLOW / DENY /               Fail closed for        A-12, A-13, A-15
Decision Contract     operation, purpose,       REQUIRE_APPROV               protected actions
                      scope, data class,        AL /                         on missing,
                      context, required         INDETERMINATE                expired,
                      approval, policy          plus reason codes,           contradictory, or
                      version.                  grant references,            indeterminate
                                                expiry, and policy           grants; safe
                                                version.                     analysis may
                                                                             continue without
                                                                             execution.
Tool Invocation       Approved plan             Invocation record,           No direct arbitrary    A-04, A-05, A-13,
Contract              step, adapter             output artifact, exit        shell/network/tool     A-15
                      ID/version,               state, timestamps,           execution from
                      bounded                   logs, and                    model text; enforce
                      arguments,                provenance.                  allowlist, argument
                      authorization                                          schema, timeout,
                      decision,                                              egress, and
                      idempotency key.                                       resource limits.
Source Ingestion      Source locator or         Immutable raw                Quarantine parse       A-06, A-07, A-10,
Contract              uploaded artifact,        artifact reference,          failures, malware      A-13
                      origin metadata,          content hash,                suspicion, rights
                      acquisition time,         source/version               ambiguity, and
                      declared access           record, extraction           untrusted
                      basis.                    status, and lineage.         embedded
                                                                             instructions; never
                                                                             invent metadata.
Evidence              Candidate                 Qualified Evidence           Retrieval rank         A-07, A-08, A-09
Qualification         passage/data,             or explicit                  alone cannot
Contract              source                    rejection/uncertain          qualify evidence;
                      identity/version,         ty record, with              failed qualification
                      context, method,          rationale and                stays a candidate
                      qualification             limitations.                 or rejected item,
                      criteria.                                              never auto-
                                                                             promoted.
Claim Assessment      Claim version,            Immutable                    No overwrite of        A-08, A-09, A-11
Contract              linked evidence           Assessment record            historical
                      and relationships,        with support,                assessments;

                                  Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 14 / 52>
                     PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

                         contradiction set,       counterevidence,             reassessment
                         applicability,           scope, uncertainty,          creates a new
                         assessment               reviewer/method,             version and may
                         method/version.          and timestamp.               change only a
                                                                               derived current
                                                                               projection.
 Artifact                Validated result,        Versioned artifact           Cannot label         A-02, A-11, A-14,
 Publication             citations,               with explicit                approved/reviewed    A-17
 Contract                method/tool              DRAFT /                      without linked
                         versions, execution      REVIEW_REQUIRE               actor, authority,
                         records, review          D / REVIEWED /               action, and event;
                         state, limitations.      APPROVED /                   partial work must
                                                  REJECTED /                   be disclosed.
                                                  SUPERSEDED state
                                                  as applicable.
 Change / Event          Actor or service,        Append-only event            No fabricated        A-12, A-14, A-17
 Contract                action,                  with schema                  approvals or
                         object/version,          version,                     execution events;
                         before/after             timestamp,                   correction is a
                         references, reason,      actor/service                linked corrective
                         authorization and        identity,                    event, not silent
                         correlation IDs.         references, and              history rewrite.
                                                  outcome.


4.5 Canonical identifiers and event envelope
Proposed identifiers: task_id, plan_id, plan_version, step_id, invocation_id, source_id, source_version_id,
artifact_id, artifact_version_id, evidence_id, claim_id, claim_version_id, relationship_id, assessment_id,
contradiction_id, approval_id, authorization_decision_id, event_id, and correlation_id. Identifiers are stable
and never reused for a different logical entity. Human-readable names are labels, not primary keys.

Every consequential event should carry event_id, schema_version, occurred_at, recorded_at, actor_type,
actor_id, action, object_type, object_id, object_version, outcome, reason_code, authorization_decision_id where
relevant, approval_id where relevant, correlation_id, causation_id, and payload_hash/reference as
appropriate. Avoid putting secrets or unnecessary personal/sensitive data into logs. Clock provenance and
ordering limitations must be documented; timestamps alone do not prove causality.



5. Domain-Agnostic Complexity-Aware Orchestration (ADR-
ORCH-001)
Status: the direction is accepted in project materials; detailed implementation choices in this section are
proposed. The architecture must not treat the accepted direction as blanket authorization to implement or
bypass current work-package and validation gates.

5.1 Request-to-answer execution lifecycle
1.   Intake: validate request, requested artifact, constraints, intended use, sensitivity, risk, and ambiguity.
2.   Plan: produce a task DAG, dependencies, expected outputs, acceptance criteria, source requirements,
     tools, budget, timeouts, and stop conditions.


                                    Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 15 / 52>
                      PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

3.   Policy preflight: verify actor/resource/action grants; check data-egress rules; mark any human approval
     gates before execution.
4.   Route: select deterministic computation, retrieval, a model, or a domain capability adapter according to
     eligibility, measured quality, privacy, reliability, tool compatibility, latency, and total cost.
5.   Execute: run bounded tasks with idempotency keys, explicit state transitions, controlled adapters, and
     durable event records.
6.   Validate: run task-specific checks; reject unsupported claims, malformed outputs, missing provenance,
     unauthorized actions, and failed acceptance criteria.
7.   Escalate: retry only within limits; route to a stronger eligible method or request human review when
     evidence, risk, or failure justifies it.
8.   Synthesize: merge outputs while preserving disagreements, provenance, assumptions, and unresolved
     issues.
9.   Deliver: publish artifact with citations, limitations, status, reproducibility metadata, and links to
     execution/evidence records.
10. Learn safely: use evaluation outcomes to propose routing/prompt/tool changes; never silently rewrite
     governance rules or self-approve.

5.2 Complexity and route selection
The router should estimate task complexity from observable features: number of dependent subtasks, domain
breadth, evidence burden, uncertainty, consequence/risk tier, need for tool execution, code/data volume,
context size, novelty, and required reproducibility. These features guide planning; they are not scientific
confidence measures.

Route eligibility is a hard filter before cost optimization. A candidate model/tool is eligible only if it meets
privacy, security, tool support, quality benchmark, reliability, and capability constraints. Among eligible
routes, select the lowest expected total cost that meets the task-specific acceptance threshold. Total cost
includes model usage, tool calls, latency, retries, and likely rework.

5.3 Routing maturity stages
Stage                                     Capability                                      Entry evidence / guardrail
A — Baseline audit                        Inspect actual invocation paths,                Repository snapshot and gap matrix; no
                                          provider config, existing agent/pipeline        inference from filenames.
                                          code, tests, and usage tracking.
B — Minimal shared core                   Normalized request/task plan; fixed             Contract tests, deterministic state
                                          configurable model route; durable state         transitions, secret handling.
                                          and usage/error tracking.
C — Controlled tools and validation       Tool adapters, bounded retries, task-           Positive/negative tool tests,
                                          specific validators, provenance-aware           authorization tests, timeout/recovery
                                          results.                                        evidence.
D — Measured cost-aware routing           Benchmark candidate routes on                   Versioned benchmark suite, quality
                                          representative tasks; route per subtask         thresholds, cost/latency reports,
                                          by eligibility and measured quality/cost.       regression guardrails.
E — Broader domain coverage               Add capability adapters and mixed-              End-to-end scenarios, mixed-domain
                                          domain planning; strengthen long-               correctness, security and reproducibility
                                          running workflow observability.                 checks.




5.4 Execution state machine
Proposed task states: CREATED → PLANNED → POLICY_CHECKED → READY → RUNNING → VALIDATING →
SUCCEEDED. Alternate terminal or controlled states: NEEDS_CLARIFICATION, WAITING_FOR_APPROVAL,


                                       Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 16 / 52>
                    PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

BLOCKED, FAILED, CANCELLED, TIMED_OUT, PARTIAL. State transitions must be validated; only the
orchestration service may advance execution state, and only after corresponding events are recorded.

5.5 Failure, retry, and escalation
   Retries are bounded and error-classified; no infinite retry loops.
   Use exponential backoff for transient provider failures; use circuit breakers for repeated outages; use
    idempotency keys for repeatable writes.
   On evidence-source outage, clearly report coverage limitations and do not silently substitute stale data as
    current.
   On validator failure, keep output in draft/failed state; do not publish as accepted.
   On permission ambiguity or policy-service failure, fail closed for protected operations.
   On conflicting agent outputs, preserve the conflict and route to evidence adjudication or human review;
    do not resolve by majority vote alone.

5.6 Authorization preflight — required sequence
1. Resolve the exact principal and service identity; do not rely on display names.

2. Resolve the target resource, operation, purpose, scope, data class, environment, and side-effect class.

3. Evaluate read/access permission separately from permission to create, modify, delete, execute, publish,
spend, submit, or release.

4. Evaluate process-specific authorization and any required independent approval; verify approval subject,
scope, expiry, policy version, and revocation state.

5. Evaluate protected-control-change authority separately. No resource owner, administrator, or model-
generated plan automatically receives this authority.

6. Check current policy, least privilege, environment restrictions, external data egress, safety constraints, and
any required human gate.

7. Persist the decision and its reasons before invocation. Bind the decision to the exact action and
resource/version; recheck if relevant context changes.

8. Execute only through the controlled adapter. Record outcome. If denied or indeterminate, do not execute;
explain the boundary and offer safe analysis, drafting, or a request for proper authorization.

The policy decision is not a substitute for an actual external system permission. A local ALLOW means only
that the platform policy allows the requested action; the target system may still deny it. The platform must
report the actual result and must not infer successful execution from an accepted request.



6. Scientific Memory and Evidence Architecture
6.1 Locked semantic pipeline
RetrievalHit → EvidenceCandidate → qualified Evidence → EvidenceRelationship → Claim → Assessment →
Reasoning → Answer

This pipeline is a semantic boundary, not just a sequence of classes. Each transition requires an explicit
service operation and validation; no automatic promotion from retrieval hit to evidence or from evidence
existence to claim support is permitted.



                                   Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 17 / 52>
                       PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

6.2 Core entities
Entity                                                           Required semantic responsibilities (proposed schema
                                                                 contract)
Source                                                           Origin identity, publisher/owner, source type/classification,
                                                                 jurisdiction, license/access, canonical URI, retrieval time,
                                                                 publication/effective dates, authenticity checks.
Document                                                         Source-linked artifact/version, title, publication/effective dates,
                                                                 jurisdiction, language, checksum, parser version, access class,
                                                                 supersession status.
DocumentChunk / KnowledgeUnit                                    Stable identity, document version, location/section, content
                                                                 hash, extraction metadata, semantic type, parent lineage.
RetrievalHit                                                     Query/run ID, chunk/document/source identity, method, raw
                                                                 score, rank, timestamp, retrieval configuration; score
                                                                 explicitly labeled relevance/ranking only.
EvidenceCandidate                                                Retrieved material with provenance and contextual snippet;
                                                                 candidate state and reason for qualification/rejection; never
                                                                 equivalent to qualified evidence.
Evidence                                                         Qualified evidentiary unit with origin type and ID, exact
                                                                 source span/observation reference, context, qualification
                                                                 method, limitations, and provenance.
EvidenceRelationship                                             Typed relation to claim: SUPPORTS, CONTRADICTS,
                                                                 PARTIALLY_SUPPORTS, PARTIALLY_CONTRADICTS,
                                                                 QUALIFIES; scope, strength/rationale, reviewer/method,
                                                                 applicability.
Claim                                                            A proposition with text, type, domain, scope, qualifiers,
                                                                 time/context, and lifecycle state; cannot self-report its own
                                                                 support or confidence.
Assessment                                                       Versioned evaluation of a claim at a time using defined
                                                                 method, evidence set, applicability, assumptions, uncertainty,
                                                                 conflicts, reviewer/algorithm version, and rationale.
Contradiction                                                    Structured conflict between claims or evidence with type,
                                                                 scope, time, population/model/context, source quality,
                                                                 resolution status, and unresolved reason.
Experiment / Observation / FailureRecord                         Protocol/version, conditions, materials, instrument/calibration
                                                                 context, units, data, deviations, observation, failures, analysis,
                                                                 responsible actor, and provenance.
AuditEvent / ExecutionRecord                                     Actor, action, resource, request/task IDs, policy decision,
                                                                 input/output hashes, timestamps, versions, result, error, and
                                                                 linked evidence artifacts.




6.3 Assessment history and current projection
   Assessment records are immutable historical evaluations. Reassessment creates a new Assessment with its
    own evidence snapshot, method version, timestamp, and rationale.
   Claim.current_assessment_id or a similar current projection may support efficient reads, but it is not
    authoritative history and must be rebuildable from assessment events.
   Legacy Claim.confidence fields, if present in a future implementation, must not be treated as authoritative
    until all consumers and migrations are audited; avoid fabricated default values.
   An unassessed claim is valid. Do not manufacture confidence because a schema or UI expects a number.
   Changing evidence qualification or a source version must not silently rewrite historical assessments;
    create a new assessment or explicit supersession event.

6.4 Confidence and score firewall
Quantity                                   Meaning                                       Forbidden substitution
BM25 / lexical score                       Lexical retrieval relevance/ranking.          Not evidence strength, truth probability,
                                                                                         or claim confidence.

                                      Document 04 v0.1 • Proposed architecture • Not approved
<PARSED TEXT FOR PAGE: 18 / 52>
                         PHARMACEUTICAL PROFESSOR SYSTEM | DOCUMENT 04 | DRAFT FOR OWNER EVALUATION

Embedding similarity                         Semantic retrieval relevance/ranking.           Not scientific support or confidence.
RRF / reranker score                         Fusion or ranking score.                        Not probability that a claim is true.
Source classification                        Metadata about source/document type             Not claim confidence or evidence
                                             or evidence category under an explicit          relationship strength.
                                             taxonomy.
Evidence relationship assessment             Method-specific judgment of how                 Not a universal truth score; must retain
                                             evidence bears on a specific claim in           rationale and scope.
                                             context.
Claim assessment                             Assessment output from an explicit,             Must not be computed as retrieval score,
confidence/uncertainty                       versioned methodology when defined              evidence count, mean agent confidence,
                                             and justified.                                  or consensus.
Model self-confidence / agent consensus      Model/process output metadata, if               Not scientific evidence and not a
                                             captured.                                       replacement for expert review.




6.5 Contradiction handling
Contradiction detection should generate candidate conflicts, not silently resolve them. Compare proposition
scope, population, intervention/exposure, endpoint, time, model/system, methods, units, inclusion criteria,
and source version. Store conflicts as first-class records; distinguish direct contradiction, scope mismatch,
temporal change, methodological disagreement, measurement inconsistency, and apparent contradiction
caused by incompatible definitions. Resolution requires an explicit rationale, cited evidence, and reviewer or
approved method. Unresolved conflict remains visible in downstream answers.

6.6 Retrieval design
   Use hybrid lexical + vector retrieval where evaluation demonstrates benefit; retain lexical-only fallback.
   Apply filters for source permission, date/effective status, jurisdiction, lifecycle stage, document type,
    language, and project scope before or during ranking.
   Use reciprocal-rank fusion (RRF) or another evaluated fusion strategy, then optional reranking; preserve
    each raw score and method.
   Deduplicate at source/document/chunk levels without losing source/version lineage.
   Query expansion is logged and cannot silently change the user's intended proposition; show query terms
    or expansion provenance where material.
   Version embeddings, chunking/parser strategy, retrieval config, filters, and reranker; reindexing must
    preserve stable source/document identity.
   If no adequate evidence is found, return an explicit evidence gap and explain search scope rather than
    inventing support.



7. Pharmaceutical Lifecycle Capability Architecture
Pharmaceutical expertise is implemented as versioned domain capability packs over shared services—not as
isolated agents with private, incompatible memories. Each capability defines inputs, outputs, domain
vocabulary, evidence expectations, methods/tools, risk tier, reviewers, and validation templates.

Capability pack                              Scope                                           Architecture controls
Discovery & target biology                   Target/indication hypotheses,                   Mechanistic claims linked to primary
                                             mechanism-of-action evidence, target            sources; hypothesis/fact labels;
                                             validation, assay interpretation,               alternative hypotheses; reproducible
                                             novelty/IP landscape, biomarker                 literature search.
                                             concepts.
Medicinal chemistry & candidate              Structure/property analysis, SAR,               Structure identifiers and versioning;
selection                                    synthesis planning support, selectivity,        computational result provenance; no