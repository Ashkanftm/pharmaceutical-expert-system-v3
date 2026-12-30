"""Live-register Wave16 verifier with guarded authoring and dry-run modes."""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as builder

EVIDENCE = builder.OUT


def load(name):
    with (EVIDENCE / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def next_uncovered(reverse_rows, reviewed_ids, limit=20):
    return [(position + 2, row) for position, row in enumerate(reverse_rows)
            if row["Obligation_ID"] not in reviewed_ids][:limit]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--verify-only", action="store_true", help="validate live records without writing (default)")
    modes.add_argument("--dry-run", action="store_true", help="show whether guarded authoring can proceed; never write")
    modes.add_argument("--author", action="store_true", help="attempt authoring only when every source has an approved oracle")
    args = parser.parse_args(argv)

    reverse, _, _, _ = (builder.read(key) for key in ("reverse", "forward", "components", "at"))
    overlay = load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
    dispositions = load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")
    contracts = load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")
    cases = load("P2-34_DESIGN_VERIFICATION_CASES.csv")
    reviewed_rows = [row for row in overlay if row.get("Decision") == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"]
    reviewed_ids = [row["Source_Unit_ID"] for row in reviewed_rows]
    if len(reviewed_ids) != len(set(reviewed_ids)):
        raise ValueError("duplicate reviewed source IDs in P2-28 overlay")
    reviewed = set(reviewed_ids)
    disposition_ids = [row["Source_Unit_ID"] for row in dispositions]
    if len(disposition_ids) != len(set(disposition_ids)) or set(disposition_ids) != {row["Obligation_ID"] for row in reverse}:
        raise ValueError("P2-28 full dispositions contain duplicate, missing, or orphan source IDs")

    batch = next_uncovered(reverse, reviewed)
    ids = [row["Obligation_ID"] for _, row in batch]
    if len(ids) != len(set(ids)):
        raise ValueError("live reverse register has duplicate IDs in the next batch")
    overlay_by_id = {row["Source_Unit_ID"]: row for row in reviewed_rows}
    atoms_by_source = {}
    for row in contracts:
        atoms_by_source.setdefault(row["Source_Unit_ID"], []).append(row)
    cases_by_atom = {}
    for row in cases:
        cases_by_atom.setdefault(row["Atomic_Obligation_ID"], []).append(row)

    for sid in reviewed:
        row = overlay_by_id[sid]
        if row["Scope"] == "APPLICABLE":
            if len(atoms_by_source.get(sid, [])) != 1 or len(cases_by_atom.get(sid, [])) != 1:
                raise ValueError(f"{sid}: applicable reviewed source must have exactly one contract and case")
            atom = atoms_by_source[sid][0]
            case = cases_by_atom[sid][0]
            if atom["Atomic_Obligation_ID"] != sid or atom["Verification_Case_ID"] != case["Verification_Case_ID"]:
                raise ValueError(f"{sid}: broken exact-ID or contract/case linkage")
        elif atoms_by_source.get(sid) or cases_by_atom.get(sid):
            raise ValueError(f"{sid}: non-applicable reviewed source has derived records")

    missing_oracles = [row["Obligation_ID"] for _, row in batch if not row.get("Oracle_Criterion", "").strip()]
    result = {
        "mode": "dry_run" if args.dry_run else "author" if args.author else "verify_only",
        "reviewed_count": len(reviewed),
        "batch_count": len(batch),
        "batch": [{"position": pos, "source_id": row["Obligation_ID"]} for pos, row in batch],
        "first_uncovered": ids[0] if ids else None,
        "missing_source_specific_oracles": missing_oracles,
        "writes_performed": False,
    }
    if args.author:
        print(json.dumps(result, ensure_ascii=False))
        print("authoring refused: live reverse register has no complete approved source-specific oracle map", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
