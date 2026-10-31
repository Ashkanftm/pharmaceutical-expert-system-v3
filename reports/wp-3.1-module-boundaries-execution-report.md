# WP-3.1 Module Boundaries Execution Report

## Scope and repository state

**Final status: FORMALLY ACCEPTED by the owner on 2026-10-31.** This closure supersedes the historical readiness recommendation below; that recommendation is retained for audit history. The accepted architectural baseline is the WP-3.1 module-boundary/composition architecture defined in `docs/ARCHITECTURE_INDEX.md`.

- Branch: `wp-3.1-module-boundaries`.
- HEAD: `10714c31a788f3a46521f15540b1183b6d514afa`, verified before and after work; no branch movement.
- The task began with existing unstaged WP-3.1 implementation and documentation changes. These were preserved; this task made only scoped edits to the architecture index, this evidence report, and the architecture test.
- The task did not stage or commit, push, create a PR, switch branches, reset, or rebase.
- Owner decision recorded: “WP 3.1 is formally accepted. Change the approved scope, architecture and governance rules.” The implemented record is limited to the clearly specified acceptance and approved architecture-baseline change. No substantive scope additions/removals or replacement governance rules were specified.

## Findings and disposition

| Finding | Disposition | Evidence and residual limits |
|---|---|---|
| F-01 — composition boundary | **CLOSED technically** | `composition/__init__.py` owns settings loading, runtime logging configuration, and in-memory/SQLite selection. `api/app.py` delegates app runtime creation to `compose_local_assessment(None)` and injects the returned runtime into its assessment route. The module-level default `app = create_app()` uses this default path. `api/local_server.py` delegates adapter/runtime creation to composition while retaining HTTP server creation, CLI parsing, process start, and server lifecycle. `test_default_fastapi_app_uses_composition_runtime` sends a valid request through a default-created FastAPI app while asserting composition delegation; local-server tests assert composition delegation and server injection. Source AST assertions find no prohibited concrete-adapter/config imports in API modules. | AST assertions cover statically declared imports and do not prove behavior of arbitrary computed dynamic imports. No such bypass appears in inspected API implementation. `local_assessment.py` requires explicit repository factory and storage mode, so no default adapter fallback remains there. |
| F-02 — architecture test review | **CLOSED technically** | `test_architecture_boundaries.py` checks relative/absolute import forms, nested/conditional imports, import direction for domain/application/infrastructure, composition ownership, API entry points, protocol surface conformance, and runtime/test separation. The extract helper resolves relative imports with `importlib.util.resolve_name`; package/submodule imports are both recorded. | The AST parser naturally handles syntactic Python imports but not arbitrary dynamic import targets or alias/data-flow semantics. Concrete protocol checking compares callable presence, signatures, and resolved type hints, which is useful but is not a substitute for static assignment compatibility. The tests avoid asserting implementation-only internal call graphs beyond the intended boundary. |
| F-03 — strict typing and SQLite conformance | **PASS** | Fresh strict Mypy passed for all 25 source files. The architecture test compares SQLite and in-memory adapter methods against `AssessmentRepository` signatures and resolved hints. | Runtime tests exercise SQLite persistence and repository operations. Windows cannot execute POSIX permission-mode assertions; see skips under F-04. |
| F-04 — quality evidence | **PASS with environment skips** | Fresh Ruff lint, Ruff format check, strict Mypy, unittest discovery, pytest, and `git diff --check` passed. Exact commands/results are below. | Two permission-mode tests skipped because POSIX file modes are unavailable on Windows. This does not verify Windows ACL behavior. |

## Fresh verification (2026-10-31, environment local date)

Commands ran using the existing `backend/.venv` under Python 3.14.7 on Windows, from `backend/`, with `PYTHONPATH=src` set for the Python tool invocations.

| Command | Exit | Result |
|---|---:|---|
| `.venv\Scripts\ruff.exe check src tests` | 0 | All checks passed. |
| `.venv\Scripts\ruff.exe format --check src tests` | 0 | 34 files already formatted. |
| `.venv\Scripts\mypy.exe --strict src/pharma_expert` | 0 | No issues in 25 source files. |
| `.venv\Scripts\python.exe -m unittest discover -s tests -v` | 0 | 69 tests ran, 2 skipped; suite OK. |
| `.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests` | 0 | 67 passed, 2 skipped, 101 subtests passed. |
| `git diff --check` (repository root) | 0 | No whitespace errors. Git printed LF-to-CRLF working-copy notices for existing modified text files. |

Both runners skipped `test_existing_database_permissions_are_not_changed` and `test_new_database_file_is_created_with_owner_only_permissions` because POSIX file modes are unavailable. Test counts above are fresh for this task. Earlier numbers in historical report versions are superseded, not erased.

## Changed in this task

- `backend/tests/test_architecture_boundaries.py` — added a default FastAPI startup-path test with a real TestClient request and composition call assertion.
- `docs/ARCHITECTURE_INDEX.md` — removed stale duplicate/contradictory F-01 PARTIAL status; records current implementation, test evidence limits, intended package responsibilities, and intentionally unimplemented boundaries.
- `reports/wp-3.1-module-boundaries-execution-report.md` — reconciled finding disposition, fresh evidence, residual limitations, and acceptance status.
- `reports/latest_task_report.md` — mandatory AI evaluation report updated separately.

Other WP-3.1 working-tree changes observed at task start were preserved.

## Historical acceptance assessment (superseded 2026-10-31)

Recommendation: **READY FOR OWNER ACCEPTANCE** for the technically scoped WP-3.1 module-boundary work. F-01 through F-04 have direct implementation and fresh verification evidence recorded here. Residual technical limitation: static architecture checks cannot guarantee absence of arbitrary dynamically computed imports; the inspected entry-point implementation and runtime tests provide additional evidence. PostgreSQL runtime support, identity/authorization, scientific computation, knowledge retrieval, provider integrations, reporting, and durable audit remain intentionally unimplemented and outside WP-3.1 closure evidence.

This was an engineering recommendation only. It is superseded by the formal owner acceptance recorded at the top of this report and in `docs/ARCHITECTURE_INDEX.md`; the historical text is preserved as audit history.

## Formal closure and accepted baseline

Owner acceptance date: **2026-10-31**. WP-3.1 is **FORMALLY ACCEPTED** for module boundaries, composition ownership, API entry-point responsibilities, dependency direction, adapter contracts, boundary tests, and the verification evidence documented above. The approved target architecture is now the accepted architectural baseline. Acceptance is limited to WP-3.1; PostgreSQL runtime support, identity/authorization implementation, scientific computation, knowledge retrieval, provider integrations, reporting, durable audit, and other unimplemented capabilities remain outside this acceptance.

The owner statement also refers to changing scope and governance rules, but no substantive additions/removals or replacement governance text were supplied. This record therefore makes no unrelated scope change and changes no access, execution, protected-component, or future-approval authority/control. A further owner decision is required to specify any such amendments.
