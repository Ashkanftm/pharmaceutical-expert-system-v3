# Source authority decision package checkpoint — candidate v1

Completed 2026-10-27, Asia/Tehran. Workspace: `D:Molecule to MarketV.3`, branch `main`, no commits; existing project files untracked. No application features were changed.

## Verified and bounded closure

- The owner successor dated 2026-10-27 (SHA-256 `e47343e1a239ae34181394e1c9a2191d42a31211b68c0133965d1d3891f0be4a`) selects exact archive 584 (SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`) for active **V.2 documentation** and supersedes 090 only in that scope. This closes the outer V.2 archive-choice fact. Member-level authority and V.3 applicability remain pending.
- Exact D03 member source/matrix comparison found two formatting-only paragraph separator mismatches (L01-S01-C04/C05) and two matrix span-contamination mismatches (L02-S10-C04 includes L03 material; L03-S10-C05 includes later version notes). All four remain `UNRESOLVED_AUTHORITY`.
- Available D02 has 25 topic IDs including AT-003 and five OPEN items. Available D04 has 17 components, nine contracts, ten invariants; component-specific invariant allocation and downstream acceptance/test/evidence links remain unverified.
- Old bundle manifest has 34 rows and six stale hash entries: `CHECKPOINT.md`, `clause_discrepancy_report_candidate_v1.csv`, `clause_matrix_candidate_corrected_v1.csv`, `clause_source_extract.json`, `extract_clause_rows.py`, `L03-S10-C05_diff.json`. The original bundle was not modified in this task.

## New artifacts

- `source_authority_decision_register_candidate_v1.csv` — SA-D01 through SA-D09 with authority, alternatives, closure evidence, status.
- `source_authority_memorandum_candidate_v1.md` — decision-ready owner package; not signed or sent.
- `source_identity_hash_index_candidate_v1.csv` — 19 byte-bound source/control identities.
- `four_clause_reassessment_candidate_v1.csv` and `four_clause_full_text_candidate_v1.json` — exact source/matrix strings and classifications.
- `d02_traceability_gaps_candidate_v1.csv` and `d04_traceability_gaps_candidate_v1.csv` — source-backed inventories with explicit missing links.
- `readiness_gate_evidence_candidate_v1.csv` — GAP-07, PA-00C/PA-00D/PA-01/WP-00, S0-G0, G0, D07/D08, and five D02 open items.
- `decision_package_validation.json`, `build_evidence.py`, `validate_decision_package.py`, and `artifact_sha256_manifest.csv`.

## Commands executed

- 2026-10-27T13:54:13+03:30: PowerShell manifest hash loop on prior bundle — exit 0; 34 rows, 0 missing, six mismatched hashes as above.
- 2026-10-27T13:54:53+03:30: `Get-FileHash -Algorithm SHA256` on key owner, gate, roadmap, and archive records — exit 0; identities in new source index.
- `& 'C:UsersAshkanAppDataLocalPythoninpython.exe' evidence/subplan_a/authority_decision_20261027T1354_candidate_v1/build_evidence.py` — exit 0; 19 sources, four clauses, 30 D02 rows, 36 D04 rows.
- 2026-10-27T14:12:45+03:30: `& 'C:UsersAshkanAppDataLocalPythoninpython.exe' evidence/subplan_a/authority_decision_20261027T1354_candidate_v1/validate_decision_package.py` — exit 0; zero validation failures and six historic manifest mismatches documented.
- 2026-10-27T14:12:53+03:30: `& 'C:UsersAshkanAppDataLocalPythoninpython.exe' evidence/subplan_a/remediation_20261027T134255+0330/validate_candidates.py` — exit 0; 174 unique IDs, four unresolved discrepancies, 25/5/17/9/10 inventories.

## Current status and next bounded action

Subplan A source coverage: **HOLD / NOT PASSED**. S0-G0: prior bounded historical PASS/EXIT record, current V.3 applicability unverified. G0: **BLOCKED / CONFLICTED AUTHORITY**. GAP-07 and all five D02 open items remain open. PA-00C/PA-00D remain unauthorized/blocked; PA-01 unverified; WP-00 partially verified.

Obtain an attributable decision against SA-D02 through SA-D09, beginning with exact V.3 source hierarchy and missing revision/plan dispositions. Then validate the four bounded clause corrections against the chosen source, complete traceability, reassess S0-G0 applicability, and only then seek a separate criterion-level G0 decision. The memorandum is ready for the authorized decision-maker; this task did not send it or impersonate approval.
