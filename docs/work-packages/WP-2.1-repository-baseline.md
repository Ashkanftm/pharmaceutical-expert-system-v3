# WP-2.1 — Repository baseline and Git hygiene

**Audit date:** 2026-10-29 (Asia/Tehran)
**Status:** PARTIAL pending commit of this reconciliation. The defined repository criteria are otherwise satisfied; WP-2.2 and WP-2.3 are not started.

## Observed repository state

Commands were run from `D:\Molecule to Market\V.3`. Git root is that directory. Current branch is local `main`; `HEAD` is commit `3ebc2be4a118faafe08a3e3c480d2e70cf224e71` (`Reconcile V3 baseline validator paths`). Existing repository history is preserved; this is not an initial commit. No remote is configured, so only the local branch and commit are verifiable. Author identity is already configured as `Ashkanftm <Ashkanftm73@gmail.com>` and was not changed.

The current working tree reports only untracked `V.2/` and `owner files/`. Both are protected owner material and are intentionally excluded from staging; neither directory was modified or staged. Ignored local material includes `.phase1-check/`, `.vite/`, `frontend/node_modules/`, `frontend/dist/`, Python caches, build/egg-info output, and runtime logs.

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
| 2.1.9 new V3 baseline commit | PASS (bounded local evidence) | Commit `3ebc2be4a118faafe08a3e3c480d2e70cf224e71` exists on local `main` and contains the reviewed baseline reconciliation. Existing history is preserved; no claim is made about a remote because none is configured. |
| 2.1.10 working-tree artifact reconciliation | PASS (scoped) | Current status is limited to intentionally protected, untracked `V.2/` and `owner files/`; they are excluded from staging and were not modified. `git diff --check` exits 0. LF-to-CRLF messages are Git warnings from `core.autocrlf` handling, not whitespace errors; no mass normalization occurred. The baseline validator exits 0 with 25 topics, 5 open items, 17 components, 6 requirements, 174 clauses, four corrected clauses, and zero failures. The separate Subplan A structural validator exits 0 with 13 sources, 174 clause rows, 170 exact matches, 4 historical mismatches, and zero validation failures; this is not Subplan A gate acceptance. |

## Generated-data and commit policy

- Commit synthetic fixtures and small deterministic test data when they are required to reproduce tests and contain no personal, licensed, sensitive, or secret material.
- Exclude local/user-derived data, licensed or restricted source material, personal or patient data, large datasets, runtime databases, caches, logs, build output, and generated artifacts that can be recreated. Record the generation command or provenance without copying restricted data.
- Commit messages use `<type>: <imperative summary>`; keep one bounded purpose per commit. Do not rewrite existing messages or history.

## Changelog

- **2026-10-29 — commit retry outcome:** Explicit staging of only this WP-2.1 record and `reports/latest_task_report.md` was rejected because Git could not create `.git/index.lock` (`Permission denied`). No files were staged, no commit was created, and no permissions or protected directories were changed. The prior local baseline commit remains valid evidence, but this reconciliation is left uncommitted; status is therefore PARTIAL until the owner resolves the repository index permission issue.

- **2026-10-29 — WP-2.1 closure reconciliation:** Rechecked the repository after commit `3ebc2be4a118faafe08a3e3c480d2e70cf224e71`. The prior blocked-commit statements are superseded: the bounded commit exists on local `main`, and `git diff --check` exits 0. No remote is configured, so remote default-branch or push state is outside evidence. Current untracked `V.2/` and `owner files/` are protected and intentionally excluded; the tree is not described as globally clean. LF-to-CRLF notices are warnings, not errors, and no mass normalization occurred. Both validators pass; the Subplan A historical mismatch count remains distinct from Subplan A gate acceptance.

- **2026-10-29 — WP-2.1.1 remediation recheck:** Required read-only checks completed from the V3 root: branch `main`; recent history `8a09fc6`, `02e396a`, `8a09fc6` as reported by the bounded command; `.git/index.lock` absent; `.git` ACL output includes explicit deny entries for write/delete/read-permissions on the current sandbox principals. The current worktree contains modified `README.md`, `evidence/subplan_a/source_inventory.csv`, `reports/latest_task_report.md`, and `tools/validate_subplan_a.py`, plus untracked `V.2/` and `owner files/`. The exact reviewed candidate set required for staging is not unambiguous in the local baseline/report, and it does not match the current worktree snapshot. No staging, cached diff check, or commit was attempted. No ACLs, permissions, V.2 content, source authority, gates, or other work packages were changed.
- **2026-10-29 — source-plan mismatch:** The available local WP-2.1 document defines clauses 2.1.1–2.1.10 only. No locally available 2.1.11 or 2.1.12 clause was found in the bounded baseline/report inspection; neither clause is marked PASS or added.

- **2026-10-28:** Recorded repository/Git inspection and item-level WP-2.1 disposition. Added line-ending and commit-policy documentation. Initial clean commit and clean-tree claims remain open because history already exists and owner changes are present.
- **2026-10-28:** Rechecked branch, index lock/process state, ACLs and index-write capability. `main` is locally verified. Index write remains blocked by `Permission denied`; no permissions were changed and no commit was created. Existing baseline validator evidence remains unresolved pending authoritative hash recomputation.
- **2026-10-28:** Re-ran the bounded validators with the available project Python runtime (all exit 0) and reconciled superseded candidate/intermediate CSVs. Explicit staging was retried for the reviewed path list but remained blocked by `.git/index.lock` permission denial; no commit or clean-tree claim is made.
- **2026-10-28 — Owner-directed correction:** The changes to `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv` were intentional edits made during reconciliation, not an accidental broad rewrite. The four previously reported traceability mismatches were addressed for the V3 working extraction by those edits. Earlier statements describing those four corrections as unresolved are historical and superseded by the owner approval below. Preserve the prior entries for auditability. WP-2.1 closure remains subject to its other outstanding requirements. The accidental untracked file `bject FullName, Length` was identified as extraneous command-output residue and deleted at the owner's direction.

- **2026-10-28 — Owner-directed status clarification:** The four corrected rows are owner-approved and resolved for the V3 working extraction. `tools/validate_subplan_a.py` is a separate legacy traceability comparison of historical V2 v1.6 matrix wording against the historical V2 Document 03 source; its 170 exact / 4 `MISMATCH_NO_EXACT_SEQUENCE` output is preserved as historical-source comparison evidence and does not indicate that the approved V3 CSV corrections remain unresolved. The historical source and validator outputs remain unchanged, and this clarification does not independently validate the V3 corrections or close WP-2.1 while Git baseline/index/commit issues remain.
