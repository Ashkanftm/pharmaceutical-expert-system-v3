# Pharmaceutical Expert System V3
> **Mandatory AI-agent instruction:** Read and obey the repository-root [AGENTS.md](AGENTS.md) before planning or modifying this project.
> **Engineering execution:** Follow the canonical [PROJECT_ENGINEERING_POLICY.md](PROJECT_ENGINEERING_POLICY.md): Software Execution First, proportionate traceability, executable evidence, and substantive verification without duplicate documentation gates.

> **Controlling execution sequence:** Use the owner-adopted [V3 Main Execution Plan rev1.1](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/V3_AUTHORITATIVE_MAIN_EXECUTION_PLAN_rev1.1_COMPREHENSIVE.docx) and [adoption/authority record](docs/controlled_sources/AUTHORITATIVE_MAIN_EXECUTION_PLAN/OWNER_ADOPTION_RECORD_2026-11-06.md) for all current phases, tasks, work packages, execution coordination, evidence, verification, and release sequencing. It controls sequence only; Catalog v1.0/D03 controls requirements and D02 rev15.13 controls architecture/technical direction. The owner-approved clinical scope expansion and its technical reconciliation status are recorded in [the controlled decision](docs/OWNER_DECISIONS/ODR-2026-12-21-CLINICAL-CDSS-SCOPE-EXPANSION.md) and [impact register](docs/OWNER-SCOPE-CHANGE-CLINICAL-CDSS-001_IMPACT_REGISTER.md). The older [execution-plan snapshot](docs/EXECUTION_PLAN.md) is historical and is not the current sequencing authority.
> **Current technical readiness:** Owner-approved scope permits advisory patient-specific CDSS workflows, subject to qualified-professional review. Existing implementation and technical specifications have not yet been reconciled to that scope; this repository runtime is not ready for real patient records or clinical recommendations. Synthetic data remains mandatory for development, demonstrations, tests, benchmarks, and other non-production evaluations.
> **Handoff readiness:** See [dimension assessment](docs/TECHNICAL_SPECIFICATION_DIMENSION_MATRIX.csv), [specification assessment](docs/TECHNICAL_SPECIFICATION_ASSESSMENT_2026-11-07.md), and [work-package readiness](docs/WORK_PACKAGE_READINESS_2026-11-07.md).

V3 is an early implementation of an evidence-linked pharmaceutical assessment system. It contains Python domain models, application workflows, a JSON API, local source ingestion/retrieval, persistence adapters, and a React/TypeScript interface. The owner has expanded intended scope to advisory patient-specific clinical decision support, but the current runtime does not generate clinical recommendations and is not ready to process real patient records. Existing clinical/scientific validity and production safeguards are not established.

## Repository structure

- `backend/src/pharma_expert/domain/`: validated scientific/evidence records; no scientific recommendations are generated.
- `backend/src/pharma_expert/application/`: use cases, repository port, and unimplemented AI orchestration port.
- `backend/src/pharma_expert/api/`: JSON transport and local application entry point.
- `backend/src/pharma_expert/infrastructure/`: configuration, logging, and storage adapters.
- `frontend/`: React and TypeScript user interface.

## Backend

Requires Python 3.11 or newer. The backend uses a `src` layout, so from the repository root set `PYTHONPATH` to `backend/src` and run the unit tests:

```powershell
$env:PYTHONPATH = (Resolve-Path .\backend\src).Path
python -m unittest discover -s backend/tests -v
```

On a POSIX shell, run the equivalent command:

```sh
PYTHONPATH=backend/src python -m unittest discover -s backend/tests -v
```

The optional live PostgreSQL adapter tests run when `PHARMA_TEST_POSTGRES_DSN` is set; CI supplies a PostgreSQL 17 service. Without that DSN, those integration tests are skipped. This validates the adapter only and does not claim that PostgreSQL is configured for the application runtime.

Build a wheel with `python -m pip wheel --no-deps ./backend --wheel-dir dist`. The canonical FastAPI/Uvicorn service is started from the repository root with `python -m pharma_expert.api`; install the pinned project dependencies first (`uv sync --project backend --locked`). It binds to `127.0.0.1`. The existing standard-library compatibility server remains available as `python -m pharma_expert.api.local_server --port 8000` with its existing routes.

### Runnable FastAPI service (WP-3.2)

The canonical service reads and validates settings before binding. Optional environment variables are `PHARMA_HOST` (default `127.0.0.1`; other hosts are rejected), `PHARMA_PORT` (default `8000`; integer `0`â€“`65535`, where `0` selects an OS-assigned port), `PHARMA_DATABASE` (unset means temporary in-memory storage; set to opt into local SQLite), and `PHARMA_LOG_LEVEL` (default `INFO`; `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`). PostgreSQL remains the declared canonical database but has no configured runtime; readiness describes successful local runtime composition and does not claim PostgreSQL health.

`GET http://127.0.0.1:8000/health` (also `/health/live`) is storage-independent liveness. `GET http://127.0.0.1:8000/ready` (also `/health/ready`) is successful startup/composition readiness. All responses carry `X-Request-ID`; a bounded `[A-Za-z0-9._:-]` value of at most 128 characters is accepted, otherwise a random ID is generated. Errors use `{"error":{"code":"...","message":"...","request_id":"..."}}`, preserve HTTP status semantics (including 404 and 422), and omit internal exception details. Operational JSON logs include timestamp, level, event, and request metadata; request bodies and durable audit data are not logged or recorded.

For diagnosis, run `python -m pharma_expert.api` in a terminal. Invalid configuration exits with status 2 and a `startup_error` diagnostic before a listener is created. Check `/health` for process liveness and `/ready` for successful local runtime composition.

The implemented workflow can register evidence with explicit provenance, submit claims linked to registered evidence, and record assessments with an outcome, uncertainty level, rationale, and explicit evidence conflicts. The in-memory repository is a development adapter and is not durable storage.

## Frontend

Requires Node.js 20.19+ or 22.12+. From the `frontend/` directory:

```powershell
npm ci
npm run typecheck
npm run build
npm test
npm run dev
```

Vite prints the local development URL after `npm run dev`. No environment variables or external services are required for the current scaffold.

## Quality checks (WP-2.3)

Install/sync the pinned backend tools and frontend dependencies, then run the same validation command used by CI:

```powershell
uv sync --project backend --locked --extra test --extra lint --extra security --extra typecheck
Set-Location frontend
npm ci --include=dev --ignore-scripts
Set-Location ..
uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py
```

On POSIX shells, run from the repository root:

```sh
uv sync --project backend --locked --extra test --extra lint --extra security --extra typecheck
(cd frontend && npm ci --include=dev --ignore-scripts)
uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py
```

Use Python 3.11â€“3.14 and Node.js 22.12+ or 24. ESLint 10.0.0 checks frontend JavaScript modules; strict TypeScript 7.0.2 checks TS/TSX syntax and types. The root validator runs Ruff format/lint, mypy, backend unittest, Prettier, ESLint, TypeScript, frontend Node tests, and lockfile dependency audits. It stops at the first failure, prints each command and exit status, and returns that failure code. If `frontend/node_modules` is absent, it prints `npm install --include=dev --ignore-scripts --cache .npm-cache-wp23` setup instructions and exits nonzero without installing dependencies. `npm ci --include=dev --ignore-scripts` is the clean CI install; local recovery used `npm install --include=dev --ignore-scripts --cache .npm-cache-wp23`. Run `uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py --self-test` to verify failure propagation.

## Current limitations

The project has no authentication or authorization infrastructure, durable audit storage, or validated scientific or clinical recommendations. Optional local persistence is available only when explicitly configured; assessment records still capture a human-entered result and the software does not infer it.

## Local assessment flow (WP-V3-01)

Run the canonical FastAPI/Uvicorn API from the repository root (settings may also come from `PHARMA_PORT`, `PHARMA_DATABASE`, and `PHARMA_LOG_LEVEL`; host is fixed to loopback):

    python -m pharma_expert.api

The same entry point accepts `PHARMA_HOST` (must be `127.0.0.1`), `PHARMA_PORT` (0â€“65535; the supported port override), `PHARMA_DATABASE` (optional SQLite path), and `PHARMA_LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`). Invalid configuration stops startup with a clear message and nonzero exit. `/health/live` reports process liveness; `/health/ready` reports readiness only after validated startup and runtime construction. These checks do not claim PostgreSQL is connected or ready. `/api/v1/status` continues to identify PostgreSQL as canonical but not configured at runtime. Responses carry an `X-Request-ID`; a valid 1â€“128 character `[A-Za-z0-9._:-]` ID is preserved, otherwise a UUID is generated. Operational JSON logs include request metadata but omit request/response bodies. The legacy `python -m pharma_expert.api.local_server --port 8000` command remains available for compatibility.

Run Vite from frontend/:

    npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

Open http://127.0.0.1:5173/. Both services bind to loopback. Vite proxies /api to the Python service; no general CORS access is enabled. By default each request uses a fresh in-memory repository, and refreshing the page or restarting the service loses records. Optional persistent mode is documented below. This existing local demo flow is not a clinical decision-support capability: use synthetic examples only, do not enter identifiable patient data, and do not rely on recorded outcomes for clinical decisions.

The domain and application layers are transport-neutral. The FastAPI adapter uses the pinned FastAPI, Pydantic, and Uvicorn runtime dependencies declared in `backend/pyproject.toml`. Frontend dependencies are pinned in `frontend/package-lock.json`.

The current flow records a human-entered outcome and uncertainty; it does not generate clinical recommendations or scientific conclusions. Its response still includes a non-clinical notice and sets substantiation to not_validated as an implementation limitation. A source link records provenance; it does not establish the claim.

### Optional persistent local storage (WP-V3-02 engineering interpretation)

The default API command above remains temporary and stores no records between requests. To opt in to a persistent local SQLite file, choose a directory you control that already exists and pass its database path:

    python -m pharma_expert.api.local_server --port 8000 --database ./local-data/assessments.sqlite3

Create the local-data directory yourself before starting the server. The API remains loopback-only. The status endpoint reports persistent_local_file when this mode is active, and assessment responses carry the same storage mode. Records persist across requests and service restarts. Stop the API before deleting the database file to remove those records. Use synthetic demonstration data for project examples. The owner handles external legal and permitted-use determinations; the system does not assess or record them. This option does not add encryption, authentication, backup, or retention management.

The frontend reads /api/status when it loads and displays the reported storage mode. If the status request fails or returns malformed content, it says the mode is unavailable rather than claiming temporary storage.
