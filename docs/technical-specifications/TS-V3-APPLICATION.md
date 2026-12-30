# TS-V3-APPLICATION — Workflow and Application Ports

**Version:** 1.0 | **Status:** COMPLETE — VERIFICATION PENDING | **Work:** WP-3.1/3.2, WP-4.1; Plan Phases 6, 8, 10

## Purpose and boundaries

> **Scope reconciliation note (2026-12-21):** Existing application contracts model human-recorded assessments and do not define patient-specific clinical reasoning, professional review/final decision, or patient/general-knowledge isolation. Reconcile under `OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001` before implementing expanded behavior.

Coordinates domain operations through abstract ports and the Professor execution kernel. Application workflow is independent of transport and concrete persistence. The Professor kernel resolves explicit versioned capabilities, dispatches registered handlers, performs structural record/evidence integrity checks, retrieves local source candidates, builds bounded task DAGs and now executes ready DAG nodes sequentially with dependency-aware partial results. It does not yet provide free-text intent inference, automatic task decomposition, durable task scheduling/queueing, input/output reference resolution, acceptance-check evaluation, LLM/provider orchestration, evidence-quality reasoning or clinical reasoning.

## Interfaces and processing

Assessment workflow accepts typed request and AssessmentRepository; checks claim/evidence references, creates assessment with explicit outcome/rationale/uncertainty and returns typed result. Repository port supports create/get/list with uniqueness and lookup semantics. No concrete adapter selection in workflow.

### Command and result boundary

An application command carries command_id, correlation_id, schema_version, caller context, and typed payload. A result carries the same IDs, terminal status, typed value or typed failure, and references to records created or read. Commands are immutable after validation. Application code validates referenced IDs before mutation and passes one complete aggregate to the repository.

Application failures use the closed categories invalid_input, not_found, conflict, operation_not_permitted, dependency_unavailable, deadline_exceeded, cancelled, and internal_failure. Infrastructure exceptions are translated at the repository adapter boundary. Transport maps these categories according to TS-V3-API and never branches on exception text.

Cancellation is cooperative and checked before mutation and before commit. Once committed, cancellation cannot relabel the durable result. Partial analytical output is allowed only when the command result schema explicitly records completeness and missing stages; assessment creation has no partial-success state.

## Professor command execution

The current `Professor` application service accepts an immutable `ProfessorCommand` containing command ID, capability ID, operation, payload and data class. It resolves the active definition from `CapabilityRegistry`, rejects unknown capabilities and undeclared operations, denies patient-specific data unless the capability explicitly permits it, and executes only an installed handler. The runtime registry contains one available structural scientific-record completeness review and two gated definitions for patient-record processing and clinical recommendation generation.

The response carries command ID, capability ID/version, completion status, handler result, declared limitations and whether qualified-professional review is required. Current handlers provide structural scientific-record completeness review, structural claim/evidence integrity review and registered-local-source candidate retrieval. Retrieval relevance and structural integrity are not evidence quality or scientific validity. Capability discovery and execution are exposed through the A-01 HTTP gateway. Capability state is not inferred from the presence of a specification or a registry row. The current implementation has no authenticated principal, protected registry authoring, durable command/task lifecycle, free-text routing, durable task scheduler/queue, input/output reference resolver, acceptance-check evaluator or professional review workflow. The data-class field is caller-declared and is not a patient-data classifier. Patient-data and clinical-output capabilities remain fail-closed; callers must not submit patient-identifiable content.

## Data, state, errors, recovery

Domain records remain typed/versioned. Invalid references reject before mutation; duplicate identifiers return conflict; storage errors map to stable application errors. Mutations must be atomic at repository boundary. Retries are only for idempotent operations.

The current bounded runtime performs one attempt. A future retry requires a declared idempotent port, classified transient failure, explicit bounded composition policy, and no possible duplicate side effects. Mutations additionally require repository deduplication with a matching canonical request digest. A 30-second default request deadline does not imply cancellation.

### Use-case contract and lifecycle

Commands contain command_id, correlation_id, schema_version, optional authenticated principal and authorization decision reference, and one typed payload. At the current API boundary, request_id is copied to correlation_id. Results contain the same command/correlation identifiers, a stable result identifier when created, lifecycle status, provenance references, limitations, and either a typed value or typed failure. Application handlers do not accept transport dictionaries.

Command lifecycle is RECEIVED -> VALIDATED -> RUNNING -> SUCCEEDED|REJECTED|FAILED, with PARTIAL only for future schemas that enumerate completed and missing stages. Insufficient evidence is a typed INCONCLUSIVE assessment outcome within a SUCCEEDED command; it is not command failure or transport partial success. CANCELLED is available only to a future handler that declares cooperative cancellation and has not committed; after commit the committed result remains authoritative. Caller timeout or disconnect does not change command state.

Stable application failures are InvalidCommand, NotFound, Conflict, OperationDenied, DependencyUnavailable, DeadlineExceeded, OutcomeUnknown, and InternalFailure. Each carries code, safe message, retryability, next action and correlation ID. Infrastructure exceptions are translated once at the adapter/application boundary. Until a route and handler explicitly configure retry policy, attempts equal one. The current API exposes no result lookup or command-status resource, so an uncertain commit is reported as non-retryable OutcomeUnknown rather than resubmitted.

## Security/provenance/observability

No direct credentials, environment access, network, storage implementation or transport. Preserve evidence links and uncertainty. Correlation-aware redacted logs occur at edges.

## Acceptance and verification

Repository protocol conformance; success, invalid reference, duplicate, adapter failure, evidence linkage and import-boundary tests. Professor-specific tests cover capability registry ordering and uniqueness, immutable commands, handler dispatch, unsupported operations, gated clinical execution, patient-data denial, structural evidence integrity, DAG ordering, independent-task continuation, dependency blocking and the authorized plan-execution API. CI run `52735441201` and Quality run `52735441197` pass on the current branch head. The four Python versions each pass 273 tests and 216 subtests; three Node versions pass typecheck/tests/build; live PostgreSQL adapter tests and dependency audits pass. These results verify the implemented runtime contracts, not task acceptance or scientific/clinical validity.

## Phase 3 use-case contract

**Controlling bounded-runtime disposition:** this section plus `TS-V3-PHASE2-ENGINEERING-DECISIONS.md` controls over earlier retry/lifecycle wording in this specification. Current handlers execute once, expose no result lookup/status route, and do not support cancellation or partial transport success. `request_id` is the transport correlation ID and is copied into `correlation_id`; no separate tracing identity is required at this boundary. An uncertain commit is reported as non-retryable `outcome_unknown`; no client resubmission is safe.

RegisterEvidence accepts one validated Evidence. SubmitClaim accepts a stable claim ID, statement, and one or more typed evidence relationships; all evidence must exist and relationship claim IDs must match. AssessClaim accepts an existing claim, outcome, uncertainty, nonblank rationale, assessed evidence IDs, and optional conflicts. Assessed evidence must exist and be linked to the claim. Insufficient evidence produces INCONCLUSIVE; other outcomes produce COMPLETED.

Commands validate references before mutation. Duplicate IDs map to conflict; absent references to not_found; invalid state or domain values to domain_rejected; adapter unavailability to dependency_unavailable. Each command has one repository transaction boundary. No workflow owns HTTP status, environment lookup, retry policy, authentication, provider selection, or logging configuration. No planner, scheduler, provider, export, or protected operation is enabled here.
