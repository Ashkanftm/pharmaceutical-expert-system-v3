# Step 28 Wave17 O66?O85 runner reconciliation ? 2026-12-09

## Result

The Wave17 runner now derives oracle coverage from the live reviewed frontier. It retains historical oracle rows only for source IDs whose dispositions are marked reviewed, validates only current batch rows, and returns those rows in current source order. The current live overlay reports 353 reviewed source units; the next frontier is O66?O85. Historical O46?O65 oracle rows remain in the register and are not reopened. The live register has no source-specific oracle rows for O66?O85, so guarded dry-run refuses authoring with all twenty IDs listed and `writes_performed: false`.

## Preservation and freeze hashes

The six freeze-hash mismatches identified during recovery remain unresolved. No frozen backup of the relevant pre-task files was found, and the relevant project files are untracked in this working tree, so prior bytes cannot be compared against an independently established baseline. No P2-28 source data, P2-29/P2-34 artifacts, Step 30, Step 39, Catalog/D02, domain registry, or historical report was modified.

## Verification

- Focused Wave runner tests passed: `uv run --no-project --python 3.12 python -m unittest tools.test_phase2_wave_runners` (exit 0).
- Runner verify-only completed (exit 0); reported 353 reviewed and O66?O85 as the 20-row frontier.
- Runner dry-run refused as expected (exit 2); all twenty missing source-specific oracles were listed, with no writes.
- Closure validator passed (exit 0); status `STRUCTURAL_AND_SOURCE_MECHANISM_PASS`, reviewed sources 353. Step 39 readiness remains `NOT_EVALUATED`.
