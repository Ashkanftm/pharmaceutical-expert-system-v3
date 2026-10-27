# Subplan A remediation checkpoint

Timestamp: 2026-10-27, 13:42–13:53 +03:30 (final verification at 2026-10-27T13:52:45.0015022+03:30).
Workspace: `D:\Molecule to Market\V.3`; branch `main`; no commits; project files untracked.

## Preservation

Existing Subplan A artifacts, verifier, and report were copied before candidate work into this directory. Original pre-remediation hashes are recorded in the prior task report and recoverable from these preserved copies. `models.py` (SHA-256 `41703C57AB4E68D23797E5BD2844230C4F92E794FC0D4897C567528688FF04A0`) and `test_domain_models.py` (SHA-256 `5910E22B19417A2CE8DDB1F197BE14227CA99AE5991BF4D6E16092370C57364B`) were checked and not modified. Source documents under V.2 were read-only.

## Candidate artifacts

- `source_authority_lineage_register_candidate_v1.csv`
- `missing_source_search_record_candidate_v1.md`
- `clause_discrepancy_report_candidate_v1.csv`
- `clause_matrix_candidate_corrected_v1.csv`
- `clause_source_extract.json` and four per-ID `*_diff.json` files
- `d02_topic_coverage_candidate_v1.csv`, `d02_open_items_candidate_v1.csv`
- `d04_component_traceability_candidate_v1.csv`, `d04_contract_traceability_candidate_v1.csv`, `d04_invariant_traceability_candidate_v1.csv`
- `readiness_evidence_assessment_candidate_v1.csv`, `readiness_and_gate_assessment_candidate_v1.md`
- `remediation_report_candidate_v1.md`
- `analyze_clause_candidates.py`, `extract_clause_rows.py`, `build_candidate_artifacts.py`, `validate_candidates.py`

All are candidates, not approved sources or gate decisions. Original V.3 matrices and verifier were not replaced.

## Verification commands and results

1. `& 'C:\Users\Ashkan\AppData\Local\Python\bin\python.exe' tools/validate_subplan_a.py` — exit 0; 13 bound source entries; 174 IDs; 170 exact paragraph matches; four mismatches; 25 topics; five open items; 17 components; nine contracts; ten invariants; zero structural failures.
2. `& 'C:\Users\Ashkan\AppData\Local\Python\bin\python.exe' evidence/subplan_a/remediation_20261027T134255+0330/validate_candidates.py` — exit 0; candidate counts and ID uniqueness valid; four discrepancy IDs retained unresolved.
3. `git diff --check` — exit 0; no committed baseline, so coverage of untracked content is limited.
4. `extract_clause_rows.py` — exit 0; Catalog hash confirmed `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`, size 78,508; occurrences found 2/2/1/1 for the four clauses. L02 has one body paragraph; L03 source paragraph indexing has a numbering mismatch with the old matrix locator and requires authority/source locator review.
5. `git diff --check` — exit 0; untracked-file limitation applies.
6. Candidate artifact hashes are in `artifact_sha256_manifest.csv` (manifest excludes itself to avoid circular hashing).

Some earlier exploratory extractor runs had wrong span boundaries and one console-encoding failure; these were corrected before the final candidate build. Treat only final extractor output and validation above as current. An initial artifact hash command attempted to hash its own output and hit a read conflict; the manifest was then generated excluding itself. Candidate extraction still depends on document locators and does not establish authority or approved occurrence selection. The per-clause JSON captures full matrix/source text for comparison.

## Unresolved issues and exact next action

1. Obtain exact plan v2.1, D02 rev15.8, and D04 v1.2 bytes and approval evidence, or competent dispositions authorizing alternatives.
2. Obtain competent reconciliation of archive 090 vs 584 approval/source precedence, including D03 member status and Catalog occurrence policy. Until then all four clause discrepancies remain unresolved.
3. Obtain attributable dispositions for all five D02 open items, including the broader status of AT-003 through AT-009 and AT-016 through AT-025.
4. Request D04 invariant-to-component allocation and actual work package/test/evidence traceability; do not infer the current all-ten mapping.
5. Close GAP-07 and readiness evidence as scoped in candidate matrices; retain PA-00C/PA-00D NOT AUTHORIZED while prerequisites remain open.
6. Treat S0-G0 PASS/EXIT as bounded prior decision only. G0 remains blocked/conflicted until competent authority resolves the archive/source conflict and issues a current criterion-level decision in sequence.

No application implementation or Subplan B work has started.
