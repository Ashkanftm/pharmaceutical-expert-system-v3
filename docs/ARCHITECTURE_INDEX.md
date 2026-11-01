# Architecture index

> **Mandatory AI-agent instruction:** Read and obey the repository-root [AGENTS.md](../AGENTS.md) before planning or modifying this project.

The controlling scientific/technical scope boundary is recorded in [`docs/DECISIONS.md`](DECISIONS.md) under **Pharmaceutical Expert System scope boundary (2026-11-01)** and summarized in [`docs/V3_WORKING_BASELINE.md`](V3_WORKING_BASELINE.md). System architecture excludes governance, legal/regulatory, licensing/permitted-use, and organizational approval decisions.

## Accepted WP-3.1 baseline (2026-10-31)

**Status: FORMALLY ACCEPTED by the owner, 2026-10-31.** The approved WP-3.1 module-boundary and composition architecture in this index is the accepted architectural baseline. Acceptance covers module boundaries, composition ownership, API entry-point responsibilities, dependency direction, adapter contracts, boundary tests, and the verification evidence recorded in `reports/wp-3.1-module-boundaries-execution-report.md`. It applies only to WP-3.1 and does not accept unrelated work packages or claim unimplemented capabilities. The prior readiness recommendation is retained as historical evidence and superseded by the owner acceptance and final closure record.

This baseline decision does not itself authorize unrelated scope expansion or change access, execution, protected-component, or future-approval controls. No replacement governance text or substantive scope additions/removals were specified.

The separate subsequent owner delegation is recorded in `docs/DECISIONS.md` under **V3 owner project authority delegation (2026-10-31)**; it does not change the accepted WP-3.1 architecture.

## Current WP-3.1 implementation (2026-10-31)

`composition/` owns runtime construction, runtime configuration, and concrete dependency selection. `api/app.py` creates the default FastAPI app by requesting a runtime from composition; `api/local_server.py` requests a runtime when creating the local HTTP server and retains CLI, process-start, and server lifecycle responsibilities. API modules handle transport and request conversion without selecting concrete adapters. `application/` defines the workflow and repository contract; `infrastructure/` supplies configuration, logging, and SQLite implementations. `domain/` has no project-layer imports.

The test suite checks declared imports with AST parsing, repository protocol conformance, composition calls from both API entry paths, and a real FastAPI request through an app created with the default composition path. The AST checks cannot discover arbitrary runtime behavior such as computed dynamic imports. See `reports/wp-3.1-module-boundaries-execution-report.md` for the current evidence and limitations.

## Runtime shape

V3 is one modular Python application in `backend/src/pharma_expert/`, with a separate frontend in `frontend/src/`. Package boundaries are code organization boundaries, not service boundaries. They do not imply processes, network calls, queues, or distributed infrastructure. Empty packages mark intentionally unimplemented responsibilities.

## Thirteen logical boundaries

| # | Boundary and package/path | Responsibilities and public interfaces | Allowed dependencies / forbidden dependencies | Status | Future split criteria |
|---|---|---|---|---|---|
| 1 | Application configuration — `infrastructure/config.py` | `Settings`, `ConfigurationError`; validated runtime settings | Composition may consume it. Domain and workflow must not depend on configuration. | Implemented | Split if configuration grows into independently owned profiles or schemas. |
| 2 | API and request handling — `api/` | `AssessmentApi`, FastAPI `app`, local request and server handlers; transport validation/conversion. `api/local_server.py` remains the local process entry point and owns HTTP server lifecycle/CLI behavior. | API may call workflow/application and domain constructors, and delegate runtime setup to composition. Concrete adapter selection and runtime configuration belong to composition. Domain must not import API. | Implemented; FastAPI and local HTTP entry points coexist | Split transport adapters if independently maintained; keep one application. |
| 3 | Identity and authorization — `identity/` | Reserved package; no identity or authorization interface is defined | Future API/composition integration only. Must not make domain depend on transport or credentials. | Unimplemented intentionally; no auth behavior | Split only for an approved identity use case and explicit security design. |
| 4 | Domain models — `domain/` (`models.py`, `evidence/`, `claims/`, `assessments/`) | Stable records and domain invariants; current public exports remain in `domain` | Standard library only; no API, configuration, persistence, integrations, AI orchestration, or application imports. | Implemented records in `models.py`; subpackages provide explicit map without duplicate models | Split models when independently cohesive domain rules justify it. |
| 5 | Scientific computation — `scientific/` | Reserved package for future explicit computation contracts | May depend on domain value types; no API, configuration, persistence, integration, or AI orchestration dependencies. | Unimplemented intentionally; no algorithms | Split when a specified, validated computation has a stable contract. |
| 6 | Scientific evidence and knowledge retrieval — `knowledge/` | Reserved package for retrieval contracts and evidence inputs | May depend on domain types; sources/adapters must remain outside domain and behind explicit contracts. | Unimplemented intentionally; no source or retrieval behavior | Split when approved sources, rights, provenance, and operational needs are specified. |
| 7 | AI orchestration — `application/ai_port.py` | `AssessmentOrchestrator` protocol only | Application port may use generic request types; provider adapters belong in infrastructure/integrations. No provider calls are present. | Contract only; unimplemented | Split if orchestration has multiple stable use cases or independently maintained policies. |
| 8 | Workflow execution — `application/assessment_workflow.py` | `AssessmentWorkflow`, `AssessmentRepository` protocol, in-memory adapter and workflow errors | Depends on domain and abstract ports; no transport or concrete persistence dependency. | Implemented | Split use cases by cohesive domain capability if growth requires it. |
| 9 | Persistence — `infrastructure/` | SQLite adapter; `SQLiteAssessmentRepository`, storage errors; PostgreSQL is selected canonically in WP-2.2 but no runtime adapter is configured here | Adapters implement application ports and use domain records. Workflow/domain must not import concrete adapters. | SQLite implemented; PostgreSQL runtime unimplemented | Split adapter package if additional stores warrant independent maintenance. |
| 10 | Audit and operational logging — `infrastructure/logging.py` | `JsonFormatter`, `configure_logging` for operational logs | Infrastructure/composition may emit operational events. No durable audit contract or database trail exists. | Operational JSON logging implemented; durable audit intentionally unimplemented | Define separately only after event, actor, retention, and correction semantics are approved. |
| 11 | Reporting — `reporting/` | Reserved package for future reporting contract | May consume application/domain outputs; no API, persistence, or provider dependency in domain. | Unimplemented intentionally | Split when a specified report format, audience, and lifecycle exist. |
| 12 | External integrations — `integrations/` | Reserved package for future external adapter contracts | Adapters may implement application ports; domain/workflow must not call external systems directly. | Unimplemented intentionally; no external calls | Split when an approved external system has a stable contract and operational requirements. |
| 13 | Testing and fixtures — `backend/tests/` | unittest suites and synthetic fixtures, including `test_architecture_boundaries.py` | Tests may import runtime packages; runtime package must never import tests/fixtures. | Implemented outside runtime package | Separate fixture helpers only if reuse and maintenance justify it. |

`composition/` loads validated `Settings`, configures operational logging, and selects the in-memory or SQLite repository used by local assessment requests. The local server entry point creates and runs the loopback HTTP server; it remains responsible for server lifecycle and CLI/process behavior. `api/app.py` exposes the FastAPI application. No new process or service is introduced.

Dependency direction: API entry points → application ports/use cases → domain; composition → application contracts/domain and selected infrastructure implementations; infrastructure adapters → application ports and domain; reporting/scientific/knowledge capabilities may consume domain types through explicit contracts; integrations implement application ports. Domain is independent. Workflow is independent of transport and concrete storage. Only composition may select/configure concrete implementations. Tests are outside `src/`.

Audit distinction: the current JSON logger is operational logging. It is not durable, append-only audit evidence and provides no database audit subsystem.

V.3 working design and scope: `docs/V3_WORKING_BASELINE.md`. First package criteria: `docs/V3_FIRST_IMPLEMENTATION_PACKAGE.md`. Optional persistence engineering interpretation: `docs/WP_V3_02_LOCAL_PERSISTENCE.md`. Requirement-to-component and selected invariant links: `evidence/subplan_a/v3_working_baseline/`. The 17-component D04 architecture is a historical design input, not a claim that all components are implemented.
