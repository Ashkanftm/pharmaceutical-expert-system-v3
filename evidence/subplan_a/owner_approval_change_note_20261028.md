# Owner approval change note — V3 working extraction

**Date:** 2026-10-28

The project owner approved the four corrections already present in `v3_working_baseline/clause_matrix_v3_working.csv` for `L01-S01-C04`, `L01-S01-C05`, `L02-S10-C04`, and `L03-S10-C05`. Their V3 working-CSV disposition is therefore **approved and resolved for the working extraction**. No separate validation check is required for that approval.

The four CSV rows and their corrected working text are preserved. The historical V2 matrix, Catalog source/member, dated candidate packages, and legacy comparison remain unchanged as historical evidence. The legacy comparison still records 170 exact matches and four `MISMATCH_NO_EXACT_SEQUENCE` results because it compares historical V2 matrix wording with the historical V2 Document 03 member; it does not reopen the approved V3 rows and is not independent validation of the V3 CSV.

The active V3 structural validator now checks structure and historical hash preservation without requiring a particular four-row correction set. Remaining source-authority, gate, implementation, acceptance, and repository baseline blockers remain open where separately recorded.

## Evidence

- `evidence/subplan_a/v3_working_baseline/clause_matrix_v3_working.csv`
- `evidence/subplan_a/v3_working_baseline/validation_summary.json`
- `evidence/subplan_a/validation_summary.json`
- `tools/validate_v3_working_baseline.py`
- `tools/validate_subplan_a.py`
