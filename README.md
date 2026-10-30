# Pharmaceutical Expert System V3

V3 is an early implementation of an evidence-linked pharmaceutical assessment system. It contains validated, dependency-free Python domain models, an application workflow, a transport-neutral JSON API adapter, and a minimal React and TypeScript status shell. It does not make clinical decisions or scientific recommendations.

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

Build a wheel with `python -m pip wheel --no-deps ./backend --wheel-dir dist`. Start the API with `python -m pharma_expert.api.local_server --port 8000`.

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

Use Python 3.11–3.14 and Node.js 22.12+ or 24. ESLint 10.0.0 checks frontend JavaScript modules; strict TypeScript 7.0.2 checks TS/TSX syntax and types. The root validator runs Ruff format/lint, mypy, backend unittest, Prettier, ESLint, TypeScript, frontend Node tests, and lockfile dependency audits. It stops at the first failure, prints each command and exit status, and returns that failure code. If `frontend/node_modules` is absent, it prints `npm install --include=dev --ignore-scripts --cache .npm-cache-wp23` setup instructions and exits nonzero without installing dependencies. `npm ci --include=dev --ignore-scripts` is the clean CI install; local recovery used `npm install --include=dev --ignore-scripts --cache .npm-cache-wp23`. Run `uv run --project backend --locked --extra test --extra lint --extra security --extra typecheck python tools/quality_check.py --self-test` to verify failure propagation.

## Current limitations

The project has no authentication or authorization infrastructure, durable audit storage, or validated scientific or clinical recommendations. Optional local persistence is available only when explicitly configured; assessment records still capture a human-entered result and the software does not infer it.

## Local assessment flow (WP-V3-01)

Run the Python API from the repository root (settings may also come from `PHARMA_PORT`, `PHARMA_DATABASE`, and `PHARMA_LOG_LEVEL`; host is fixed to loopback):

    python -m pharma_expert.api.local_server --port 8000

Run Vite from frontend/:

    npm run dev -- --host 127.0.0.1 --port 5173 --strictPort

Open http://127.0.0.1:5173/. Both services bind to loopback. Vite proxies /api to the Python service; no general CORS access is enabled. By default each request uses a fresh in-memory repository, and refreshing the page or restarting the service loses records. Optional persistent mode is documented below. Use synthetic examples only; do not enter identifiable patient data or rely on a recorded outcome for clinical decisions.

The backend package metadata is in `backend/pyproject.toml`; its runtime has no third-party dependencies. Frontend dependencies are pinned in `frontend/package-lock.json`.

The flow records a human-entered outcome and uncertainty; it does not generate a scientific conclusion. Responses include a non-clinical notice and substantiation set to not_validated. A source link records provenance; it does not establish the claim.

### Optional persistent local storage (WP-V3-02 engineering interpretation)

The default API command above remains temporary and stores no records between requests. To opt in to a persistent local SQLite file, choose a directory you control that already exists and pass its database path:

    python -m pharma_expert.api.local_server --port 8000 --database ./local-data/assessments.sqlite3

Create the local-data directory yourself before starting the server. The API remains loopback-only. The status endpoint reports persistent_local_file when this mode is active, and assessment responses carry the same storage mode. Records persist across requests and service restarts. Stop the API before deleting the database file to remove those records. Use synthetic or rights-cleared demonstration data only; this option does not add encryption, authentication, backup, or retention management.

The frontend reads /api/status when it loads and displays the reported storage mode. If the status request fails or returns malformed content, it says the mode is unavailable rather than claiming temporary storage.
