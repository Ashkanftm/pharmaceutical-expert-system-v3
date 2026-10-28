# Subplan A execution record — 2026-10-27

## Scope and disposition

This record executes the available evidence work in the owner's ordered Subplan A plan. It is a repository assessment, not an owner/source-authority approval, dataset-rights decision, execution authorization, or gate decision. No application feature was implemented. V.3 files were the only files changed; V.2 was read-only.

Overall source-coverage and gate exit: **HOLD / NOT PASSED**. No requested source-version or authority blocker was converted to approval by inference.

**Owner-directed superseding clarification (2026-10-28):** The four rows named in section 2 were subsequently corrected in the V3 working CSV and approved by the owner, so they are resolved for that working extraction. The legacy validator output recorded below remains a historical V2 v1.6-to-historical-V2-Document-03 comparison; it is preserved and is not evidence that the approved V3 corrections remain unresolved or that the V3 CSV was independently validated.

## 1. Source hierarchy, hashes, and bounded search

The attributable owner decision establishes one bounded hierarchy fact: `PhaseA_Owner_Disposition_Successor_2026-10-27.md` (SHA-256 `e47343e1a239ae34181394e1c9a2191d42a31211b68c0133965d1d3891f0be4a`) selects archive 584 (SHA-256 `584dc7b58e500934d58df40408b181be010fdbbef62e0a8fb06e168000431b72`) for active V.2 documentation, superseding archive 090 only for that archive selection. The owner text says gates are unchanged and does not establish member-level V.3 applicability. V.3 `DEC-002` makes V.2 documents historical inputs unless a V.3 requirement adopts them. The V.3 Catalog working reference uses D03 v1.0 SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`; this is not a source-approval decision. Other exact source/member identities are in `source_inventory.csv` and `authority_decision_20261027T1354_candidate_v1/source_identity_hash_index_candidate_v1.csv`.

Search was bounded to accessible `D:\Molecule to Market\V.2` and `D:\Molecule to Market\V.3` paths. Recursive file enumeration filtered for execution plan/two-subplan, Document 02/04, Architecture, rev15.8, and v1.2 yielded available D02 rev15.7 and D04 v1.1 files and no requested D02 rev15.8, D04 v1.2, or specifically identified two-subplan execution plan v2.1. Prior `missing_source_search_record_candidate_v1.md` records the broader V.2 recursive filename/title/member and governance searches and found only a generically titled execution plan (SHA-256 `925959f58ced148c0b1046bf1eba147e2ece087eba164a6b9ac381a78950a580`). Absence is limited to accessible project files; external stores are outside the search.

Decision-ready but unsigned choices remain SA-D02–SA-D09: adopt an exact V.3 member hierarchy with exclusions, issue a controlled V.3 package, or hold; supply each requested version or explicitly retain the identified prior version; bind the Catalog member and occurrence policy; determine D07/D08 applicability; provide/authorize a plan substitute or hold; and make attributable S0-G0 and G0 decisions in sequence. The candidate memorandum/register are not approvals.

## 2. Catalog clause mismatches

The byte-bound comparison has 174 unique clause IDs: 170 exact unique matches and four mismatches. `four_clause_reassessment_candidate_v1.csv` and `four_clause_full_text_candidate_v1.json` preserve exact comparisons and text hashes. L01-S01-C04 and C05 differ in blank paragraph separators (exact sequence false, blank-line-normalized true). L02-S10-C04 includes L03 section content; L03-S10-C05 includes later version notes. This paragraph records the historical comparison; the owner-directed clarification above supersedes its former `UNRESOLVED_AUTHORITY` disposition for the four V3 working CSV rows.

## 3. D02 open items and D04 invariant allocation

The available D02 rev15.7 yields 25 inventoried topics and five table-7 open items. None of the five closes: OPEN-01 still depends on authoritative Catalog basis and reviewed complete mapping; OPEN-02 needs authorized topic dispositions; OPEN-03 needs current D04–09 baselines/contradiction mapping; OPEN-04 needs authoritative historical decisions or competent replacements; OPEN-05 needs actual implementation, test, acceptance, and permission evidence. Requested rev15.8 is absent and no substitution decision exists.

The available D04 v1.1 yields A-01–A-17, nine contracts, and ten architecture-wide invariants. Contract-to-component links are inventoried as printed in the source. The source labels invariants architecture-wide; neither D04 v1.1 nor the current evidence provides an authoritative component-by-invariant allocation plus requirement/work-package/test/acceptance evidence. V.3's selective allocations are engineering proposals and cannot close that gap. Requested v1.2 is absent and no substitution decision exists. No open item was closed.

## 4. Authority, GAP-07, PA and WP-00

The owner successor is attributable for its stated V.2 scope: it selects archive 584, leaves GAP-07 OPEN pending owner-supplied dataset and dataset-specific review, makes no gate decision, and grants no implementation authorization. The available V.2 PA-00C evidence says NOT AUTHORIZED; PA-00D remains BLOCKED; PA-01 remains UNVERIFIED because exact plan/entry evidence is absent. WP-00 is PARTIALLY VERIFIED for documentary inventory only; there is no committed Git HEAD or accepted immutable V.3 candidate/runtime baseline. No dataset identity, provenance, rights/license/consent/contracts, permitted-purpose, classification/access, retention, representativeness, or competent disposition package was found in reviewed V.3 evidence. GAP-07 is OPEN; no dataset was used.

## 5. Gate order

The exact current V.3 scope is the local, non-clinical educational/presentation direction recorded in V.3 docs, and exact source identities are in the manifests above. The V.2 S0-G0 record is a bounded historical PASS/EXIT for its recorded scope, while the owner successor explicitly leaves gate statuses unchanged. No competent attributable decision reaffirms its applicability to this exact V.3 scope and source set; current S0-G0 disposition is therefore **NOT RECONFIRMED / HOLD**. A separate current G0 assessment is not undertaken because S0-G0 is not validly reaffirmed and G0 source authority/criterion conflicts remain unresolved. Historical G0 PASS and later HOLD evidence remain historical and conflicting; no PASS is claimed.

## 6. Verification, repository state, and next executable action

Commands and outcomes (Python executable: `C:\Users\Ashkan\AppData\Local\Python\pythoncore-3.14-64\python.exe`):

- `python.exe tools/validate_subplan_a.py` — PASS, exit 0: 13 identities, 174 clauses (170 exact/4 mismatches), 25 topics, five open items, 17 components, nine contracts, ten invariants, no structural failures.
- `python.exe evidence/subplan_a/authority_decision_20261027T1354_candidate_v1/validate_decision_package.py` — PASS, exit 0: 19 identities and candidate row-count/hash checks passed; six stale hashes in the older remediation bundle remain reported.
- `python.exe evidence/subplan_a/remediation_20261027T134255+0330/validate_candidates.py` — PASS, exit 0: expected candidate counts, zero structural failures.
- `python.exe tools/validate_v3_working_baseline.py` — PASS, exit 0: 25 topics, five open items, 17 components, six requirements, 174 clause IDs and four explicitly corrected working spans; validates structure, not authority.
- Initial `python.exe -m unittest discover -s tests -v` from `backend` — FAILED during discovery because `pharma_expert` was not importable and an import-time local-proxy acceptance test had no server.
- With `PYTHONPATH=src`, focused unit suite excluding that external-server acceptance test — FAILED: 44 tests, 2 POSIX-only skips, 1 failure (`test_invalid_database_cli_configuration_exits_cleanly`, expected child exit 2, got 1). Direct child reproduction showed `No module named pharma_expert.local_server`: subprocess did not inherit the test's source-path setup. Other 41 tests passed. This is a test invocation/environment issue evidenced by the child error, not a source-coverage result.
- `git status --short --branch` — `## No commits yet on main`; project paths are untracked. `git rev-parse --verify HEAD` — failed because no HEAD exists. Git has no tracked baseline for a conventional diff.

Bounded next action: an authorized source/gate decision-maker supplies or explicitly dispositions D02 rev15.8, D04 v1.2, plan v2.1, D03 source/member authority and occurrence policy, D07/D08 V.3 applicability, and SA-D02–SA-D09; owner supplies dataset/right evidence before real-data use. Address remaining traceability, obtain current S0-G0 disposition, and only afterward separately reassess G0. The four V3 working corrections are already owner-approved. Until then preserve HOLD, do not claim implementation authorization, and do not implement application features under this Subplan A task.
