"""Live-register Wave17 verifier and guarded Step 28 authoring runner."""
import argparse
import csv
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as builder

EVIDENCE = builder.OUT
ORACLE_FILE = "P2-28_SOURCE_SPECIFIC_ORACLE_REGISTER.csv"
ALLOWED_ORACLE_STATUSES = {"BLOCKED", "TRACE_ONLY", "DESIGN_PROPOSAL", "DESIGN_SPECIFIED", "NOT_ACCEPTED", "NOT_RUN"}
SOURCE_STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is", "it", "may", "must", "no", "not", "of", "on", "or", "shall", "should", "the", "this", "to", "with"}


def load(name):
    with (EVIDENCE / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def next_uncovered(reverse_rows, reviewed_ids, limit=20):
    return [(position + 2, row) for position, row in enumerate(reverse_rows)
            if row["Obligation_ID"] not in reviewed_ids][:limit]

def source_grounded(text, source_text):
    tokens = lambda value: {x.lower() for x in re.findall(r"[A-Za-z0-9]+", value) if x.lower() not in SOURCE_STOPWORDS}
    source_tokens, oracle_tokens = tokens(source_text), tokens(text)
    if not source_tokens or not oracle_tokens:
        return False
    return len(source_tokens & oracle_tokens) >= min(3, max(1, len(source_tokens) // 3))

def component_for(reverse_row):
    """The reverse register's recommendation remains a candidate until Step 30."""
    return "NOT_ASSIGNED"

def validate_oracle(oracle, sid, source, disposition, atom_rows, case_rows):
    status = oracle.get("Status", "")
    if status in {"ACCEPTED", "VERIFIED", "EXECUTED", "COMPLETED"}:
        return f"{sid}: oracle status cannot claim acceptance"
    if status in {"NOT_RUN", "NOT_EXECUTED"}:
        return f"{sid}: oracle status cannot claim execution"
    if status not in ALLOWED_ORACLE_STATUSES:
        return f"{sid}: invalid oracle status"
    if not oracle.get("Source_Specific_Oracle", "").strip() or not oracle.get("Boundary_Failure_Criterion", "").strip():
        return f"{sid}: incomplete oracle criteria"
    if status != "TRACE_ONLY" and not source_grounded(oracle["Source_Specific_Oracle"], source["Verbatim_Catalog_Obligation_Unit"]):
        return f"{sid}: source-specific oracle not grounded in exact source text"
    if status == "TRACE_ONLY":
        if disposition["Scope"] != "TRACE_ONLY" or disposition["Disposition"] not in {"CONTEXT_RATIONALE", "HEADING"}:
            return f"{sid}: trace-only oracle conflicts with source disposition"
        if oracle.get("Linked_Contract_ID") or oracle.get("Linked_Case_ID") or atom_rows or case_rows:
            return f"{sid}: trace-only must have no contract/case"
    elif status == "BLOCKED":
        if not oracle.get("Dependency_Blocker", "").strip():
            return f"{sid}: blocked disposition requires exact dependency"
        if atom_rows or case_rows:
            return f"{sid}: blocked source must not retain generated candidate atom/case"
    else:
        if disposition["Scope"] != "APPLICABLE" or disposition["Disposition"] not in {"OBLIGATION", "RESTRICTION_EXCEPTION", "IDENTITY_PRINCIPLE"}:
            return f"{sid}: design proposal requires applicable source disposition"
        if oracle.get("Disposition_Scope") != disposition["Disposition"] + "/" + disposition["Scope"]:
            return f"{sid}: disposition/scope mismatch"
        if oracle.get("Linked_Contract_ID") != sid or oracle.get("Linked_Case_ID") != f"P2-DV-{sid}":
            return f"{sid}: exact same-ID contract/case required for proposal"
        if atom_rows and (len(atom_rows) != 1 or atom_rows[0].get("Primary_Component") != "NOT_ASSIGNED" or atom_rows[0].get("Supporting_Components", "")):
            return f"{sid}: component must remain NOT_ASSIGNED until Step 30 adjudication"
        if atom_rows and (atom_rows[0].get("Decision") != "DESIGNED" or atom_rows[0].get("Acceptance") != "NOT_RUNTIME_ACCEPTED"):
            return f"{sid}: proposal contract has invalid maturity/acceptance"
        if case_rows and (len(case_rows) != 1 or case_rows[0].get("Execution_Status") != "NOT_RUN" or case_rows[0].get("Acceptance") != "NOT_ACCEPTED"):
            return f"{sid}: proposal case must remain NOT_RUN/NOT_ACCEPTED"
    return None

def validate_oracle_coverage(oracles, batch, reverse, dispositions, atom_rows_by_source=None, case_rows_by_source=None):
    expected = [row["Obligation_ID"] for _, row in batch]
    oracle_ids = [row.get("Source_Unit_ID", "") for row in oracles]
    if any(not sid.strip() for sid in oracle_ids):
        raise ValueError("oracle register contains blank source IDs")
    if len(oracle_ids) != len(set(oracle_ids)):
        raise ValueError("oracle register contains duplicate source IDs")
    oracle_set = set(oracle_ids)
    reviewed_ids = {row.get("Source_Unit_ID", "") for row in dispositions
                    if row.get("Decision") == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"}
    missing = [sid for sid in expected if sid not in oracle_set]
    unexpected = sorted(oracle_set - (reviewed_ids | set(expected)))
    if missing or unexpected:
        raise ValueError(f"oracle coverage mismatch: missing_source_specific_oracles={missing}; unexpected={unexpected}")
    reverse_by_id = {row["Obligation_ID"]: row for row in reverse}
    disp_by_id = {row["Source_Unit_ID"]: row for row in dispositions}
    oracle_by_id = {row.get("Source_Unit_ID", ""): row for row in oracles}
    atom_rows_by_source = atom_rows_by_source or {}
    case_rows_by_source = case_rows_by_source or {}
    for sid in expected:
        row = oracle_by_id[sid]
        src, disp = reverse_by_id.get(sid), disp_by_id.get(sid)
        if not src or not disp or row.get("Exact_Source_Reference") != src["Verbatim_Catalog_Obligation_Unit"]:
            raise ValueError(f"{sid}: source/reference mismatch")
        if row.get("Exact_Source_Reference") != disp.get("Source_Text"):
            raise ValueError(f"{sid}: oracle/disposition source-reference mismatch")
        if any(not row.get(field, "").strip() for field in ("Disposition_Rationale", "Source_Specific_Oracle", "Boundary_Failure_Criterion")):
            raise ValueError(f"{sid}: disposition rationale and oracle criteria must be nonempty")
        error = validate_oracle(row, sid, src, disp, atom_rows_by_source.get(sid, []), case_rows_by_source.get(sid, []))
        if error:
            raise ValueError(error)
    return [oracle_by_id[sid] for sid in expected]

def read_csv_bytes(path):
    raw = path.read_bytes()
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    text = raw.decode(encoding)
    try: dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error: dialect = type("CsvDialect", (), {"lineterminator": "\n"})()
    rows = list(csv.DictReader(text.splitlines(keepends=True)))
    return raw, encoding, dialect.lineterminator or "\n", rows, list(csv.DictReader(text.splitlines(keepends=True)).fieldnames or [])

def atomic_csv(path, rows, fields, encoding, newline):
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator=newline)
            writer.writeheader(); writer.writerows(rows)
            handle.flush(); os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name): os.unlink(temp_name)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--verify-only", action="store_true", help="validate live records without writing (default)")
    modes.add_argument("--dry-run", action="store_true", help="show whether guarded authoring can proceed; never write")
    modes.add_argument("--author", action="store_true", help="author only the currently released Step 28 batch")
    args = parser.parse_args(argv)

    reverse, _, _, _ = (builder.read(key) for key in ("reverse", "forward", "components", "at"))
    overlay_path = EVIDENCE / "P2-28_REVIEWED_DECISION_OVERLAY.csv"
    disp_path = EVIDENCE / "P2-28_SOURCE_UNIT_DISPOSITIONS.csv"
    overlay = load(overlay_path.name); dispositions = load(disp_path.name)
    original_dispositions_bytes=disp_path.read_bytes()
    contracts = load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")
    cases = load("P2-34_DESIGN_VERIFICATION_CASES.csv")
    reviewed_rows = [r for r in overlay if r.get("Decision") == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"]
    reviewed_ids = [r["Source_Unit_ID"] for r in reviewed_rows]
    if len(reviewed_ids) != len(set(reviewed_ids)): raise ValueError("duplicate reviewed source IDs in P2-28 overlay")
    reviewed = set(reviewed_ids)
    disp_ids = [r["Source_Unit_ID"] for r in dispositions]
    reverse_ids = [r["Obligation_ID"] for r in reverse]
    if len(disp_ids) != len(set(disp_ids)) or set(disp_ids) != set(reverse_ids): raise ValueError("P2-28 dispositions have duplicate, missing, or orphan IDs")
    batch = next_uncovered(reverse, reviewed)
    ids = [r["Obligation_ID"] for _, r in batch]
    if len(ids) != len(set(ids)): raise ValueError("duplicate IDs in next batch")
    expected_ids = ids
    atoms_by_source = {}
    for r in contracts: atoms_by_source.setdefault(r["Source_Unit_ID"], []).append(r)
    cases_by_atom = {}
    for r in cases: cases_by_atom.setdefault(r["Atomic_Obligation_ID"], []).append(r)
    for sid in reviewed:
        old = next(r for r in reviewed_rows if r["Source_Unit_ID"] == sid)
        if old["Scope"] == "APPLICABLE":
            if sid not in atoms_by_source and sid not in cases_by_atom: continue
            if len(atoms_by_source.get(sid, [])) != 1 or len(cases_by_atom.get(sid, [])) != 1: raise ValueError(f"{sid}: applicable reviewed source needs one atom and case")
            atom, case = atoms_by_source[sid][0], cases_by_atom[sid][0]
            if atom["Atomic_Obligation_ID"] != sid or atom["Verification_Case_ID"] != case["Verification_Case_ID"]: raise ValueError(f"{sid}: broken exact link")
        elif atoms_by_source.get(sid) or cases_by_atom.get(sid): raise ValueError(f"{sid}: non-applicable reviewed source has derived rows")
    result = {"mode": "author" if args.author else "dry_run" if args.dry_run else "verify_only", "reviewed_count": len(reviewed), "batch_count": len(batch), "batch": [{"position": p, "source_id": r["Obligation_ID"]} for p,r in batch], "first_uncovered": ids[0] if ids else None, "writes_performed": False}
    if args.author or args.dry_run:
        try:
            freeze_path=EVIDENCE / "PHASE2_STAGE1_AUTHORSHIP_FREEZE_2026-11-30.json"
            if not freeze_path.exists(): raise ValueError("missing authorship freeze/release record")
            freeze = json.loads(freeze_path.read_text(encoding="utf-8-sig"))
            if freeze.get("status") != "OWNER_RELEASED_STEP28_AUTHORSHIP_ONLY": raise ValueError("freeze status does not authorize Step 28 authorship")
            oracle_path=EVIDENCE/ORACLE_FILE
            if not oracle_path.exists(): raise ValueError("missing source-specific oracle register")
            oracles = load(ORACLE_FILE)
            cases_by_source = {sid: cases_by_atom.get(sid, []) for sid in expected_ids}
            oracles = validate_oracle_coverage(oracles, batch, reverse, dispositions, atoms_by_source, cases_by_source)
            reverse_by_id = {r["Obligation_ID"]: r for r in reverse}
            disp_by_id = {r["Source_Unit_ID"]: r for r in dispositions}
            if args.dry_run:
                print(json.dumps(result,ensure_ascii=False)); return 0
            # Preflight all output rows before touching any file.
            disp_before, enc, lineend, _, disp_fields = read_csv_bytes(disp_path)
            ov_before, ov_enc, ov_lineend, old_overlay, ov_fields = read_csv_bytes(overlay_path)
            original_reviewed = {r["Source_Unit_ID"]: dict(r) for r in reviewed_rows}
            baseline_dispositions=[dict(r) for r in dispositions]
            new_disp=[]; new_overlay=[]; new_atoms=[]; new_cases=[]
            for o in oracles:
                sid=o["Source_Unit_ID"]; d=dict(disp_by_id[sid]); trace=o["Status"]=="TRACE_ONLY"; blocked=o["Status"]=="BLOCKED"
                d.update({"Disposition": "CONTEXT_RATIONALE" if trace else ("OBLIGATION" if d["Disposition"]=="CONTEXT_RATIONALE" else d["Disposition"]), "Scope": "TRACE_ONLY" if trace else "APPLICABLE", "Rationale": o["Disposition_Rationale"], "Derived_Atomic_IDs": "" if trace or blocked else sid, "Decision": "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", "Work": "COMPLETED_FOR_STEP28_BATCH", "Check": "SOURCE_AND_D02_EVIDENCE_RECORDED", "Maturity": "DESIGN_EVIDENCE", "Acceptance": "NOT_ACCEPTED", "Currency": "CURRENT", "Issue": o["Dependency_Blocker"]})
                new_disp.append(d)
                new_overlay.append({k:d.get(k,"") for k in ov_fields})
                if not trace:
                    atom_id=o["Linked_Contract_ID"]; case_id=o["Linked_Case_ID"]
                    if not atoms_by_source.get(sid):
                        source=reverse_by_id[sid]["Verbatim_Catalog_Obligation_Unit"]
                        reverse_source=reverse_by_id[sid]
                        if not blocked:
                            new_atoms.append({"Atomic_Obligation_ID":atom_id,"Source_Unit_ID":sid,"Catalog_ID":d["Catalog_ID"],"Atomic_Text":source,"Lineage":"SOURCE_UNIT_RETAINED_AS_ATOMIC","Trigger":f"Evaluate deterministic synthetic fixture for {sid}; zero external effects.","Inputs":f"{sid}; {o['Source_Specific_Oracle']}","Behavior_Rules":o["Source_Specific_Oracle"],"Outputs_State":f"source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={sid.lower()}; observable criteria and limitations retained","Primary_Component":component_for(reverse_source),"Supporting_Components":"","Dependencies":o["Dependency_Blocker"],"Failures_Limits":o["Boundary_Failure_Criterion"],"Specification_Anchor":"TS-V3-CROSS-CUTTING-FOUNDATION.md#scope","Interface_Contract":"IF-04","Verification_Case_ID":case_id,"Decision":"DESIGNED","Work":"SPECIFIED","Check":"SOURCE_AND_DESIGN_ORACLE_RECORDED","Maturity":"DESIGN_EVIDENCE","Acceptance":"NOT_RUNTIME_ACCEPTED","Currency":"CURRENT","Issue":o["Dependency_Blocker"]+"; Step 30 not started"})
                    if not cases_by_atom.get(sid):
                        new_cases.append({"Verification_Case_ID":case_id,"Atomic_Obligation_ID":sid,"Catalog_ID":d["Catalog_ID"],"Purpose":f"DESIGN PROPOSAL (NOT ACCEPTED): source-specific oracle for {sid}.","Preconditions":"Schema v1; deterministic synthetic local educational fixture; no patient data; no implementation presumed.","Inputs":o["Source_Specific_Oracle"],"Expected_Observable_Result":f"{sid}: DESIGN PROPOSAL / NOT_ACCEPTED. Exact source: {source}. Proposed oracle: {o['Source_Specific_Oracle']}","Boundary_Failure":o["Boundary_Failure_Criterion"],"Evidence_Artifact":f"future evidence/phase3/{case_id}/result.json plus fixture/spec/build hashes","Pass_Criteria":f"DESIGN PROPOSAL ONLY: after specification and Step 30 authorization, assess {o['Source_Specific_Oracle']}; runtime pass is not implied.","Acceptance_Authority":"Future authorized review only; no acceptance asserted.","Case_Type":"DESIGN_PROPOSAL_NOT_ACCEPTED_NOT_EXECUTED","Execution_Status":"NOT_RUN","Acceptance":"NOT_ACCEPTED"})
            disp_by_id.update({r["Source_Unit_ID"]:r for r in new_disp})
            rewritten_disps=[disp_by_id[r["Source_Unit_ID"]] for r in dispositions]
            appended=old_overlay+[r for r in new_overlay if r["Source_Unit_ID"] not in reviewed]
            if any({k:v for k,v in r.items()} != original_reviewed[sid] for sid in original_reviewed for r in appended if r["Source_Unit_ID"]==sid): raise ValueError("pre-existing reviewed row changed")
            # Source dispositions and decision overlay are the only required mutation; contract/case base data stays immutable.
            if disp_path.read_bytes()!=disp_before or overlay_path.read_bytes()!=ov_before: raise ValueError("protected inputs changed during authoring preflight")
            # Prepare complete row overlays from existing schemas.
            contract_path=EVIDENCE/"P2-29_REVIEWED_ROW_OVERLAY.csv"; case_path=EVIDENCE/"P2-34_REVIEWED_ROW_OVERLAY.csv"
            contract_before,ca_enc,ca_eol,contract_overlay,ca_fields=read_csv_bytes(contract_path)
            case_before,cs_enc,cs_eol,case_overlay,cs_fields=read_csv_bytes(case_path)
            for atom in new_atoms:
                contract_overlay.append({k:atom.get(k,"") for k in ca_fields})
            for case in new_cases:
                case_overlay.append({k:case.get(k,"") for k in cs_fields})
            if disp_path.read_bytes()!=disp_before or overlay_path.read_bytes()!=ov_before or contract_path.read_bytes()!=contract_before or case_path.read_bytes()!=case_before: raise ValueError("protected inputs changed during authoring preflight")
            atomic_csv(disp_path,rewritten_disps,disp_fields,enc,lineend)
            atomic_csv(overlay_path,appended,ov_fields,ov_enc,ov_lineend)
            if new_atoms: atomic_csv(contract_path,contract_overlay,ca_fields,ca_enc,ca_eol)
            if new_cases: atomic_csv(case_path,case_overlay,cs_fields,cs_enc,cs_eol)
            # The builder consumes the reviewed row overlays and materializes base registers.
            builder.main()
            # Retain exact row-level design fields produced from the source oracle.
            generated_contracts=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")
            for row in generated_contracts:
                if row["Source_Unit_ID"] in expected_ids and row["Source_Unit_ID"] not in atoms_by_source:
                    authored=next(x for x in new_atoms if x["Source_Unit_ID"]==row["Source_Unit_ID"])
                    row.update(authored)
            builder.write_csv(EVIDENCE/"P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv",generated_contracts,list(contracts[0]))
            post_contracts=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")
            post_cases=load("P2-34_DESIGN_VERIFICATION_CASES.csv")
            generated_cases=load("P2-34_DESIGN_VERIFICATION_CASES.csv")
            for row in generated_cases:
                if row["Atomic_Obligation_ID"] in expected_ids and row["Atomic_Obligation_ID"] not in {r["Source_Unit_ID"] for r in oracles if r["Status"] == "TRACE_ONLY"}:
                    authored=next(x for x in new_cases if x["Atomic_Obligation_ID"]==row["Atomic_Obligation_ID"])
                    row.update(authored)
            builder.write_csv(EVIDENCE/"P2-34_DESIGN_VERIFICATION_CASES.csv",generated_cases,list(cases[0]))
            post_cases=load("P2-34_DESIGN_VERIFICATION_CASES.csv")
            trace_ids={r["Source_Unit_ID"] for r in oracles if r["Status"]=="TRACE_ONLY"}
            blocked_ids={r["Source_Unit_ID"] for r in oracles if r["Status"]=="BLOCKED"}
            if any(not any(r["Source_Unit_ID"]==sid for r in post_contracts) or not any(r["Atomic_Obligation_ID"]==sid for r in post_cases) for sid in expected_ids if sid not in trace_ids|blocked_ids): raise ValueError("contract/case postcondition failed")
            # Verify successful serialization and exact append postconditions.
            post_disp=load(disp_path.name); post_overlay=load(overlay_path.name)
            if len([r for r in post_overlay if r.get("Decision")=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"]) != len(reviewed)+len(expected_ids): raise ValueError("overlay count postcondition failed")
            if [r["Source_Unit_ID"] for r in post_overlay if r["Source_Unit_ID"] in expected_ids] != expected_ids: raise ValueError("appended rows/order postcondition failed")
            if any({k:v for k,v in r.items()} != original_reviewed[r["Source_Unit_ID"]] for r in post_overlay if r["Source_Unit_ID"] in original_reviewed): raise ValueError("prior reviewed rows changed")
            if any(next(r for r in post_overlay if r["Source_Unit_ID"]==sid) != old for sid,old in original_reviewed.items()): raise ValueError("prior reviewed bytes/rows changed")
            result.update({"reviewed_count":len(reviewed)+len(expected_ids),"batch_count":len(expected_ids),"writes_performed":True,"next_frontier":next((r["Obligation_ID"] for r in reverse if r["Obligation_ID"] not in reviewed|set(expected_ids)),None)})
            print(json.dumps(result,ensure_ascii=False)); return 0
        except Exception as exc:
            result["authoring_error"] = str(exc)
            print(json.dumps(result,ensure_ascii=False)); print(f"authoring refused: {exc}",file=sys.stderr); return 2
    print(json.dumps(result, ensure_ascii=False)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
