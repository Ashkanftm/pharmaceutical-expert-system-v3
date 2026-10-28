# WP-2.1 — Repository baseline and Git hygiene

**Audit date:** 2026-10-28 (Europe/Berlin)
**Status:** PARTIAL; items remain independently tagged below. WP-2.2 and WP-2.3 are not started.

## Observed repository state

Commands were run from `D:\Molecule to Market\V.3`. Git root is that directory. Current branch is `main`; `HEAD` is commit `02e396a` (`chore: establish V3 application foundation`). No remote is configured. Author identity is already configured as `Ashkanftm <Ashkanftm73@gmail.com>` and was not changed.

The working tree was already dirty: `docs/EXECUTION_PLAN.md` and `reports/latest_task_report.md` are modified, and `docs/work-packages/` contains pre-existing untracked files. These paths are preserved and are not included in the WP-2.1 commit. Ignored local material includes `.phase1-check/`, `.vite/`, `frontend/node_modules/`, `frontend/dist/`, Python caches, build/egg-info output, and runtime logs.

## Item status and evidence

| Item | Status tag (2026-10-28) | Evidence / decision |
|---|---|---|
| 2.1.1 initialize/verify Git repository | PASS | `git rev-parse --show-toplevel` exit 0; repository root is V3; existing history is present. |
| 2.1.2 default branch | PASS (local evidence) | `git branch --show-current` and `git branch --list main` both confirm the working branch and intended branch are `main`; no remote or host default-branch policy is configured, so this closure is limited to the local repository state. |
| 2.1.3 `.gitignore` | PASS | Existing `.gitignore` covers caches, environments, dependencies, build outputs, logs, `.env`/`.env.*` with `.env.example` exception. |
| 2.1.4 virtual environments/build outputs | PASS | `.venv/`, `node_modules/`, `dist/`, `.vite/`, `backend/build/`, egg-info and caches are ignored; observed generated paths are untracked/ignored. |
| 2.1.5 secrets/local credentials | PASS | `.env` patterns are ignored; bounded name scan found no tracked secret-like file requiring inclusion. Secret values were not read. |
| 2.1.6 generated-data policy | PASS | Policy below distinguishes synthetic fixtures from local/user-derived, licensed, sensitive, large, or runtime-generated data. |
| 2.1.7 line endings | PASS | Added `.gitattributes` with `* text=auto`; no mass conversion was run. Existing Windows/Node/Python files retain their current content. |
| 2.1.8 commit naming convention | PASS | This record defines `type: short imperative description`, with types `feat`, `fix`, `docs`, `test`, `build`, `chore`, and `refactor`; existing history is unchanged. |
| 2.1.9 new V3 baseline commit | BLOCKED | Existing history is preserved (`02e396a`). Explicit staging was attempted only for the reviewed path list, but Git cannot create `.git/index.lock` (`Permission denied`); no staging or commit occurred. |
| 2.1.10 working-tree artifact reconciliation | PARTIAL / BLOCKED | The active working matrix and validator summaries were retained. All three validators exit 0: 174 clauses, 170 exact matches, four explicitly corrected clauses, and zero failures. Superseded untracked iterations (`clause_matrix_candidate_corrected_v2.csv`, `_v3.csv`, `_v4.csv`, and `clause_matrix_v3_working.pre_hash_reconciliation.csv`) were removed as reproducible intermediate/candidate outputs; the final v1 candidate and checkpoint remain evidence. The tree cannot be declared clean because the required commit is blocked by Git index permissions and the reviewed changes remain in the worktree. |

## Generated-data and commit policy

- Commit synthetic fixtures and small deterministic test data when they are required to reproduce tests and contain no personal, licensed, sensitive, or secret material.
- Exclude local/user-derived data, licensed or restricted source material, personal or patient data, large datasets, runtime databases, caches, logs, build output, and generated artifacts that can be recreated. Record the generation command or provenance without copying restricted data.
- Commit messages use `<type>: <imperative summary>`; keep one bounded purpose per commit. Do not rewrite existing messages or history.

## Changelog

- **2026-10-29 — WP-2.1.1 remediation recheck:** Required read-only checks completed from the V3 root: branch `main`; recent history `8a09fc6`, `02e396a`, `8a09fc6` as reported by the bounded command; `.git/index.lock` absent; `.git` ACL output includes explicit deny entries for write/delete/read-permissions on the current sandbox principals. The current worktree contains modified `README.md`, `evidence/subplan_a/source_inventory.csv`, `reports/latest_task_report.md`, and `tools/validate_subplan_a.py`, plus untracked `V.2/` and `owner files/`. The exact reviewed candidate set required for staging is not unambiguous in the local baseline/report, and it does not match the current worktree snapshot. No staging, cached diff check, or commit was attempted. No ACLs, permissions, V.2 content, source authority, gates, or other work packages were changed.
- **2026-10-29 — source-plan mismatch:** The available local WP-2.1 document defines clauses 2.1.1–2.1.10 only. No locally available 2.1.11 or 2.1.12 clause was found in the bounded baseline/report inspection; neither clause is marked PASS or added.

- **2026-10-28:** Recorded repository/Git inspection and item-level WP-2.1 disposition. Added line-ending and commit-policy documentation. Initial clean commit and clean-tree claims remain open because history already exists and owner changes are present.
- **2026-10-28:** Rechecked branch, index lock/process state, ACLs and index-write capability. `main` is locally verified. Index write remains blocked by `Permission denied`; no permissions were changed and no commit was created. Existing baseline validator evidence remains unresolved pending authoritative hash recomputation.
- **2026-10-28:** Re-ran the bounded validators with the available project Python runtime (all exit 0) and reconciled superseded candidate/intermediate CSVs. Explicit staging was retried for the reviewed path list but remained blocked by `.git/index.lock` permission denial; no commit or clean-tree claim is made.
- **2026-10-28 — Owner-directed correction:** The changes to `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv` were intentional edits made during reconciliation, not an accidental broad rewrite. The four previously reported traceability mismatches were addressed for the V3 working extraction by those edits. Earlier statements describing those four corrections as unresolved are historical and superseded by the owner approval below. Preserve the prior entries for auditability. WP-2.1 closure remains subject to its other outstanding requirements. The accidental untracked file `bject FullName, Length` was identified as extraneous command-output residue and deleted at the owner's direction.

- **2026-10-28 — Owner-directed status clarification:** The four corrected rows are owner-approved and resolved for the V3 working extraction. `tools/validate_subplan_a.py` is a separate legacy traceability comparison of historical V2 v1.6 matrix wording against the historical V2 Document 03 source; its 170 exact / 4 `MISMATCH_NO_EXACT_SEQUENCE` output is preserved as historical-source comparison evidence and does not indicate that the approved V3 CSV corrections remain unresolved. The historical source and validator outputs remain unchanged, and this clarification does not independently validate the V3 corrections or close WP-2.1 while Git baseline/index/commit issues remain.
