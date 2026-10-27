# Subplan A remediation report — candidate v1

Assessment timestamp: 2026-10-27 13:42 +03:30. Project root: `D:\Molecule to Market\V.3`. Branch `main`; no commits; all existing project paths are untracked.

## Source identity and authority

The byte-bound source manifest is `source_authority_lineage_register_candidate_v1.csv`. Active package bytes are 509,997 bytes, SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`; archive 090 is a distinct 508,950-byte archive, SHA-256 `090b0950dde8aded4ae0b4d4c6b425294afee8f5931a69cff13ba63c6b3391f8`. Existing V.2 records conflict over their approval scope and source precedence. The selected archive/member bytes establish identity, not by themselves competent authority.

Available package members include D02 rev15.7 (SHA-256 `b495cd1e8eda991a6c7259977c2fb5d0640ebe7a2450ac93b20fe2be458a831f`), D03 v1.0 content reissue (SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`), D04 v1.1 (SHA-256 `482a0c7c9cdd5edc4f024aa1a5b4b3964caecf3d7ba26cb6d1fc54daad2fea56`), D07 v1.1 (SHA-256 `b094aaaf05417ffc8f217d7423d3b02b7489f76e683afc312db2522105de0cc9`), and D08 v1.1 (SHA-256 `461a36c78260655ae224d0b60d47ddd1a1a0446da6ba3c24d5f2ce3c487a01fc`). The named plan v2.1, D02 rev15.8, and D04 v1.2 were not found in searched local V.2/V.3 project records. See missing-source search record for scope and closure evidence.

Roadmap v1.7 is listed in the existing manifest as current owner-approved; that identity does not resolve the two-subplan plan or the outer archive conflict.

## Clause discrepancies

Reproducible extraction is provided by `extract_clause_rows.py` and full text/location output in `clause_source_extract.json`, bound to D03 SHA-256 above. The method concatenates `w:t` runs per direct body paragraph and preserves extracted strings; the existing matrix comparison method uses NFC normalization for paragraph comparisons. The four original matrix values do not occur as exact paragraph sequences in the byte-bound Catalog under the verifier rule. Source spans are available for review, but disposition remains `UNRESOLVED_AUTHORITY` pending a competent decision on controlling member and occurrence policy. The candidate matrix preserves all 174 original IDs and rows, retaining original wording and adding separate candidate fields; it does not silently correct the authoritative matrix.

For L01-S01-C04 and C05, the Catalog contains both transfer and later canonical occurrences. The candidate captures the last occurrence, but its selection as controlling text requires authority approval. L02-S10-C04 and L03-S10-C05 each have one extracted ID occurrence in the available member; exact text mismatch is preserved for decision. Full per-clause text and character-level operation lists are in the four `*_diff.json` files.

## D02 and D04 coverage

Available D02 rev15.7 has AT-001 through AT-025 in the current inventory; AT-003 is present. The five open issue identifiers and source issue/closure text are preserved in `d02_open_items_candidate_v1.csv`; all remain OPEN. The available source is not treated as requested rev15.8.

Available D04 v1.1 inventories A-01 through A-17, nine contracts, and ten architecture-wide invariants. The prior component matrix links contracts but maps every component to all ten invariants with explicit “allocation UNVERIFIED” language. Therefore component-level invariant allocation is incomplete/unverified. This candidate retains that limitation and does not invent allocations. Work-package, acceptance-test, and produced-evidence links are not established by the available matrices for many rows.

## Controls and gates

See `readiness_evidence_assessment_candidate_v1.csv` and `readiness_and_gate_assessment_candidate_v1.md`. The prior S0-G0 record is a bounded PASS/EXIT for a limited personal/local/non-clinical scope. G0 records conflict: PA-00B-013 states documentary PASS under archive 090, while later PA-00B-016 records request competent source-authority reconciliation and G0 HOLD. No new authority is assumed. GAP-07 remains open; PA-00C remains unauthorized; PA-00D has open dependencies; PA-01 criteria are unverified; WP-00 has no committed authorized baseline.

## Verification and limitations

Before candidate extraction, current state was recorded at `2026-10-27T13:42:55.9021217+03:30`. Initial hashes and copies of existing matrices, verifier, summary, manifest, assessment, and task report are in the sibling `remediation_20261027T134255+0330` preservation directory. `models.py` and `test_domain_models.py` remain present; no edits were made.

The source verifier is to be rerun against preserved inputs after candidate validation. Candidate row/ID validation, hash consistency, and report hashes will be recorded in the final task report. A successful structural check does not determine authority or semantic correctness. No application feature work was performed.
