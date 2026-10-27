# Pharmaceutical Expert System V3

V3 is an early implementation of an evidence-linked pharmaceutical assessment system. It contains validated, dependency-free Python domain models, an application workflow, a transport-neutral JSON API adapter, and a minimal React and TypeScript status shell. It does not make clinical decisions or scientific recommendations.

## Repository structure

- `backend/`: Python package and unit tests.
- `frontend/`: React and TypeScript frontend.
- `reports/`: task verification reports.

## Backend

Requires Python 3.11 or newer. From the repository root, run the unit tests with Python on `PATH`:

```powershell
$env:PYTHONPATH = 'backend/src'
python -m unittest discover -s backend/tests -v
```

The implemented workflow can register evidence with explicit provenance, submit claims linked to registered evidence, and record assessments with an outcome, uncertainty level, rationale, and explicit evidence conflicts. The in-memory repository is a development adapter and is not durable storage.

## Frontend

Requires Node.js 20.19+ or 22.12+. From the `frontend/` directory:

```powershell
npm install
npm run typecheck
npm run build
npm run dev
```

Vite prints the local development URL after `npm run dev`. No environment variables or external services are required for the current scaffold.

## Current limitations

The project does not implement durable persistence, HTTP serving, authentication or authorization enforcement, durable audit storage, or validated scientific or clinical recommendations. Assessment records capture a human or upstream process result; the software does not infer that result.
