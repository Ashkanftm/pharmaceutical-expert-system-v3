# Phase 2 bounded checkpoint: Step 28 batch 02

## Authority

Catalog v1.0, D02/D04 rev15.13, owner decision ODR-2026-11-07, and adopted Plan rev1.1 remain controlling. ODR-2026-11-24 authorizes routine technical design decisions. No controlling source, plan, security control, boundary, or A-01 through A-17 identity/responsibility changed.

## Recovery

Builder now preserves explicitly reviewed row decisions by stable source ID in a separate deterministic overlay. Validator checks canonical schemas, source/forward arithmetic, generated counts, referential integrity, and review markers. Population: 865 source units = 294 same-ID forward + 571 reverse-only. Generated 736 applicable atom/case pairs; 129 units have no independent atom under current rules. This residual is not a semantic determination that each is non-obligatory. Stale 738 narrative count corrected; cases remain NOT_RUN and NOT_ACCEPTED.

## Batch

Reviewed L01-S02-C02-O01/O02 against Catalog v1.0 carrier paragraph 336 and D02 reverse rows 452-453 plus component review. O01 is a compound capability duty bounded by actual capability and valid permissions; O02 prohibits inferring access, successful execution, or permission from theoretical capability. D02 recommends A-03 primary with A-02/A-12/A-09 support. Delegated judgments, rationales, and unresolved Step 29/30/34 dependency status are recorded in the source disposition CSV and review overlay. Four total units across C01/C02 are reviewed; 861 remain unreviewed.

Next: adjudicate adjacent L01-S02-C03 units, then reconcile C01-C03 Step 29/30/34 records with measurable design oracles. Step 28 remains partial; Step 39 has no independent receipt.

## Checks

- python tools/build_phase2_closure.py: completed.
- python tools/validate_phase2_closure.py: PASS structural/schema/source-mechanism only; 865 units, 294/571 lineage, 736 atoms/cases, 129 residual, 595 assignments, 418 AT rows, 10 interfaces, four review decisions preserved; Step 39 not evaluated.
- python -m py_compile tools/build_phase2_closure.py tools/validate_phase2_closure.py: PASS.
- git diff --check: only pre-existing unrelated EOF blank lines README.md:113 and docs/DECISIONS.md:217.
- No runtime tests, acceptance, or independent review claimed.
