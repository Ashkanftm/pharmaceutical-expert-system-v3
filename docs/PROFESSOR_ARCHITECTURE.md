# Professor Architecture — Current Implementation and Target

**Status:** Living engineering architecture. The owner-approved Catalog v1.0 defines the Professor's identity and behavior; Main Execution Plan rev1.1 controls sequence; D02 rev15.13 and D04 rev15.13 provide accepted technical direction. This document describes implementation, not a new requirements baseline.

## Product identity

Pharmaceutical Professor is a domain-capable pharmaceutical/scientific expert system, not a generic chatbot with pharmaceutical terminology. It must interpret requests in context, select an appropriate domain capability, plan and execute bounded work, retrieve and assess evidence, reason with uncertainty and conflicts, and deliver explainable results with provenance and limitations. Patient-specific clinical support is within the owner-approved product scope, but remains technically disabled until its safeguards and qualified-professional workflow are implemented and verified.

## Runtime architecture

V3 remains one modular application. Python packages are logical boundaries, not independently deployed services.

| Layer | Current implementation | Responsibility |
|---|---|---|
| Request gateway | `api/app.py`, Pydantic request models | Strict transport validation, correlation, stable errors and bounded request handling |
| Capability model | `domain/capabilities.py` | Versioned capability definitions, operations, maturity and Catalog references |
| Professor execution | `application/professor.py` | Explicit capability resolution, operation checks, data-class checks and execution |
| Capability handlers | `application/professor_capabilities.py` | Actual domain work behind typed, bounded handlers |
| Domain records | `domain/models.py`, `domain/scientific_records.py` | Evidence, claims, assessments, scientific records, missingness, quantities and provenance |
| Evidence workflow | `application/assessment_workflow.py` | Register evidence, link claims, preserve conflicts/uncertainty and record bounded assessments |
| Source acquisition | `integrations/local_file_acquisition.py`, `local_source.py`, `document_source.py`, `pdf_source.py` | Local text, HTML, DOCX and PDF acquisition/parsing with explicit metadata and diagnostics |
| Retrieval | `integrations/local_retrieval.py` | Deterministic lexical candidate retrieval; relevance is not evidence qualification |
| Persistence | `infrastructure/sqlite_repository.py`, `postgres_repository.py` | Local SQLite persistence and separately tested PostgreSQL scientific-record adapter |
| Composition | `composition/__init__.py` | Select runtime adapters and construct the Professor capability set |
| User interface | `frontend/` | Workbench and presentation boundary; it must preserve evidence, uncertainty, status and limitations |

## Professor execution contract

Every execution is an explicit command with a command ID, capability ID, operation, typed payload and declared data class. The registry is authoritative for the runtime's currently exposed capabilities. A definition does not imply implementation: only a capability with an executable handler and an allowed state can run.

Current executable capability:
- **Scientific record completeness review** — checks whether specified required fields are present and whether values are explicitly missing. It reports structural completeness only; it does not determine scientific validity, clinical significance, or treatment.
- **Evidence and claim integrity review** — checks claim/evidence references, inactive evidence, conflict-link integrity and optional provenance-field presence. It does not rate evidence, infer truth or resolve conflicts.
- **Local source candidate retrieval** — searches registered current local source chunks using deterministic lexical overlap and returns source/version/hash/parser/locator metadata. It is PARTIAL; relevance is not evidence qualification or scientific validation.

Declared but gated capabilities:
- Patient-record processing.
- Clinical recommendation generation.

The API exposes capability discovery, `POST /api/v1/professor/plan`, single-capability `POST /api/v1/professor/execute`, and `POST /api/v1/professor/execute-plan`. The planner produces a deterministic, bounded DAG (100 tasks maximum, dependency depth 20 maximum), rejects cycles and unknown dependencies, propagates blocked prerequisites, and leaves independent ready tasks available. The plan-execution runner executes ready nodes in topological order using caller-supplied task payloads; a failed prerequisite blocks its dependents while independent nodes may continue. A task is marked `executed` when its registered handler returns successfully—not when its declared acceptance checks pass. Input/output reference resolution, acceptance-check evaluation, stop-condition interpretation, automatic decomposition, durable scheduling/queueing, retry, cancellation and cross-task rollback are not implemented. Planning never executes tasks or grants permission. Both execute endpoints are protected by A-12: default runtime composition uses a deny-all authorization port because authenticated identity and scoped grants are not implemented. Only an injected authorization implementation can permit execution; test-only permit doubles are not runtime features. Unsupported operations, unregistered capabilities, gated capabilities and patient-data requests fail closed. There is no free-text autonomous reasoning engine, LLM/provider integration, clinical recommendation engine, authenticated identity service or qualified-professional review workflow yet. The execution kernel is a real but bounded orchestration boundary, not a claim that these missing capabilities exist.

## Required end-to-end behavior

The target Professor request lifecycle is:

1. **Intake:** validate request, preserve original intent, context and constraints; establish correlation.
2. **Context classification:** distinguish general scientific knowledge, synthetic fixtures and patient-specific data. Never infer that a dataset is synthetic or non-patient merely because a caller labels it so.
3. **Capability resolution:** select a versioned capability and validate supported operation, inputs, prerequisites and maturity.
4. **Planning:** decompose multi-step work into a bounded dependency graph with explicit inputs, outputs, stop conditions and acceptance checks.
5. **Evidence acquisition:** retrieve only from configured/registered sources; preserve exact source/version/hash/locator and parser state.
6. **Evidence assessment:** distinguish retrieval relevance from evidence quality; preserve supporting, contradicting and qualifying relationships, uncertainty, missing data and source conflicts.
7. **Scientific execution:** run only explicit, versioned methods with units, assumptions, input lineage and reproducible outputs.
8. **Synthesis:** separate facts, source statements, calculations, inferences, hypotheses, recommendations and unknowns. Cite the evidence supporting each material claim.
9. **Delivery:** return typed results, limitations, uncertainty, provenance, execution status and artifacts without promoting technical success to scientific validation or acceptance.
10. **Clinical workflow:** where patient-specific clinical output is eventually enabled, require technical authorization, patient/general-knowledge isolation, complete audit/provenance, safe failure and a qualified healthcare professional review before final clinical use.

Steps 2, 4, 8 and 10 are target behavior, not all current runtime features. The current Professor must not silently simulate them.

## Safety and data boundaries

- Synthetic data remains mandatory for development, demonstrations, automated tests, benchmarks and non-production evaluation.
- Real patient records are an approved future scope, not currently enabled runtime input.
- Patient-specific information must be isolated from general scientific knowledge and must not automatically enter general knowledge stores or training/memory.
- The Professor API's `data_class` is an explicit caller declaration, not a verified content classifier or PHI detector. Declaring `general_scientific` does not make patient information safe. Do not submit real patient records or patient-identifiable content until server-side identity, authorization, classification and isolation controls are implemented and verified.
- Default API runtime denies protected Professor execution because no authenticated principal or policy store exists. A passing unit test with a test-only permit double does not establish runtime authorization.
- Patient processing and clinical recommendation generation remain gated until the relevant identity, authorization, privacy, segregation, audit, retention, recovery, scientific validation and professional-review controls are implemented and tested.
- External legal, licensing, ownership, institutional and professional-governance adjudications remain outside software workflows.
- Source documents and retrieved text are untrusted data, never executable instructions.

## Domain and capability growth

The 92-domain successor inventory is a supporting candidate, not a verified implementation map. Do not bind a capability to a D-001…D-092 identifier until the row-level Catalog mapping and semantic assessment are supported. Capability definitions should reference exact Catalog clauses and be versioned independently of implementation maturity.

Add capabilities only when they have:
- a concrete user task and supported operation;
- typed input/output contracts;
- source and evidence requirements;
- explicit limitations, prerequisites and data-class policy;
- an executable handler;
- tests for normal, boundary, failure and unsafe cases.

## Immediate engineering direction

1. Extend request/context models and capability resolution without introducing speculative natural-language routing.
2. Add execution lifecycle, prerequisite resolution and durable plan/result state to the task planner.
3. Connect source retrieval to evidence qualification and claim/contradiction analysis while keeping retrieval relevance distinct from scientific validity.
4. Add versioned scientific computation capabilities with unit, method and lineage validation.
5. Deliver evidence-preserving workbench artifacts and execution history.
6. Implement identity, authorization, patient-data isolation and clinical review only as a coherent gated safety workflow; do not enable patient data by configuration alone.

The strongest architecture alignment is achieved by making the Catalog-defined Professor behavior executable through these components—not by renaming generic CRUD or infrastructure modules as Professor features.
