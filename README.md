# Pharmaceutical Expert System V3

> **Mandatory agent instructions:** Read and follow [AGENTS.md](AGENTS.md) and [PROJECT_ENGINEERING_POLICY.md](PROJECT_ENGINEERING_POLICY.md) before changing the repository.
> **Controlling execution sequence:** Use the owner-adopted [V3 Main Execution Plan rev1.1](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx) and [owner adoption record](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md). The plan controls sequence; Catalog v1.0/D03 controls product requirements; D02 rev15.13 controls architecture/technical direction.
> **Clinical scope:** The owner-approved [clinical CDSS scope decision](docs/OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md) authorizes future advisory patient-specific workflows. It does not establish technical readiness; real patient-data processing and clinical recommendation generation remain gated.

> Read [AGENTS.md](AGENTS.md) and follow [PROJECT_ENGINEERING_POLICY.md](PROJECT_ENGINEERING_POLICY.md) before changing the repository.

V3 implements the **Pharmaceutical Professor** defined by the owner-approved Project Catalog v1.0. The Catalog defines product identity and behavior; the owner-adopted Main Execution Plan rev1.1 controls sequence; D02 rev15.13 and D04 rev15.13 provide accepted technical direction.

The Professor is intended to interpret pharmaceutical/scientific requests, select domain capabilities, plan and execute work, retrieve and assess evidence, reason with uncertainty, and deliver explainable outputs with provenance. The current runtime is an early implementation: it has a versioned capability execution kernel, structural scientific-record and evidence/claim reviews, partial source retrieval, and bounded task-DAG planning/execution. It is not yet an autonomous conversational reasoning system.

## Current capability status

- **Executable:** scientific-record structural completeness review, structural claim/evidence integrity review, bounded DAG planning and dependency-aware task execution (handler success only; acceptance checks are not yet evaluated).
- **Partial:** registered local-source candidate retrieval with provenance.
- **Implemented foundations:** typed scientific records, evidence/claim/assessment workflows, local source acquisition and parsing (text, HTML, DOCX, PDF), SQLite persistence and a separately tested PostgreSQL scientific-record adapter.
- **Gated:** patient-record processing and clinical recommendation generation.
- **Not implemented:** authenticated identity/authorization service, automatic task decomposition, durable task scheduling/queueing, free-text intent routing, LLM/provider orchestration, evidence-quality reasoning, validated scientific computation, clinical validation and qualified-professional review workflow.

See [Professor Architecture](docs/PROFESSOR_ARCHITECTURE.md) for the runtime map, intended behavior, safety boundaries and next engineering direction.

## Repository layout

- `backend/src/pharma_expert/api/` — HTTP transport and local server entry points.
- `backend/src/pharma_expert/domain/` — immutable scientific, evidence and capability contracts.
- `backend/src/pharma_expert/application/` — Professor execution, workflows and capability handlers.
- `backend/src/pharma_expert/integrations/` — local source acquisition, parsing, registry and retrieval adapters.
- `backend/src/pharma_expert/infrastructure/` — configuration, logging and persistence adapters.
- `backend/src/pharma_expert/composition/` — runtime and capability composition.
- `frontend/` — React/TypeScript workbench.

## Run the backend

Requires Python 3.11–3.14. From the repository root:

```sh
uv sync --project backend --locked
PYTHONPATH=backend/src python -m pharma_expert.api
```

The service binds to loopback by default at `127.0.0.1:8000`. Optional settings are `PHARMA_PORT`, `PHARMA_DATABASE` (explicit local SQLite path), and `PHARMA_LOG_LEVEL`. PostgreSQL is the canonical database direction but is not composed as the application's general runtime.

## Professor API

- `GET /api/v1/professor/capabilities` — lists registered capability versions, operations, maturity and limitations.
- `POST /api/v1/professor/plan` — validates a bounded task DAG, orders dependencies and reports blocked tasks; it does not execute them.
- `POST /api/v1/professor/execute` — executes one explicitly selected capability.
- `POST /api/v1/professor/execute-plan` — executes ready tasks in a bounded DAG in topological order; failed prerequisites block dependents while independent tasks can continue.

Example request for the implemented structural review:

```json
{
  "command_id": "review-001",
  "capability_id": "scientific_record_completeness_review",
  "operation": "review",
  "data_class": "general_scientific",
  "payload": {
    "record": "<versioned pharma-expert.scientific-record envelope>",
    "required_inputs": ["assay", "yield"]
  }
}
```

The record must be a valid encoded scientific-record envelope. The response distinguishes structural completeness from scientific validity. The local retrieval capability returns candidate chunks with provenance metadata and explicitly does not qualify evidence. Unknown capabilities, unsupported operations, gated capabilities and declared patient-data requests fail closed. Both execute endpoints require an injected A-12 authorization implementation; default runtime composition denies execution because authenticated identity and scoped grants are not yet implemented. The DAG runner reports handler execution only; it does not resolve inter-task references or evaluate acceptance checks.

## Safety and data use

The owner-approved clinical scope allows future advisory patient-specific decision support, but approval of scope is not technical readiness. Real patient records and clinical recommendation generation remain disabled. The API's required data_class is caller-declared, not a PHI detector; do not submit patient-identifiable information by declaring it general scientific data. Synthetic data is mandatory for development, demonstrations, automated tests, benchmarks and non-production evaluation. Patient-specific data must remain separate from general scientific knowledge. Clinical outputs, when implemented, must pass technical safeguards and qualified-healthcare-professional review. External legal, licensing, ownership and governance adjudications are outside system workflows.

## Frontend

Requires Node.js 20.19+, 22.12+ or 24. From `frontend/`:

```sh
npm ci
npm run typecheck
npm run build
npm test
npm run dev
```

## Verification

Backend unit tests:

```sh
PYTHONPATH=backend/src python -m unittest discover -s backend/tests -v
```

Live PostgreSQL adapter integration tests run when `PHARMA_TEST_POSTGRES_DSN` is set. CI provides a digest-pinned PostgreSQL 17 service and runs Python 3.11, 3.12, 3.13 and 3.14.7.

Full repository quality validation:

```sh
uv sync --project backend --locked --extra test --extra lint --extra security --extra typecheck
(cd frontend && npm ci --include=dev --ignore-scripts)
uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py
```

Green tests verify only the behaviors exercised by those tests. They do not establish scientific validity, clinical readiness, regulatory compliance or completion of the Main Execution Plan.
