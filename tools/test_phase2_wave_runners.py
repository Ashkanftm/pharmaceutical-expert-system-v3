"""Focused tests for dynamic Wave16/Wave17 guards."""
import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

def load_runner(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class WaveRunnerTests(unittest.TestCase):
    def test_dynamic_live_frontier_refuses_historical_only_oracle_rows_without_writes(self):
        runner = load_runner("phase2_wave17")
        reverse = [{"Obligation_ID": f"L01-S01-C06-O{i:02d}", "Verbatim_Catalog_Obligation_Unit": "Duty"} for i in range(1, 86)]
        with tempfile.TemporaryDirectory() as tmp:
            runner.EVIDENCE = Path(tmp)
            def write(name, rows, fields):
                with (Path(tmp) / name).open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=fields)
                    writer.writeheader(); writer.writerows(rows)
            overlay_fields = ["Source_Unit_ID", "Decision", "Scope"]
            write("P2-28_REVIEWED_DECISION_OVERLAY.csv", [{"Source_Unit_ID": f"L01-S01-C06-O{i:02d}", "Decision": "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", "Scope": "TRACE_ONLY"} for i in range(1,66)], overlay_fields)
            disp_fields = ["Source_Unit_ID", "Source_Text", "Source_Span", "Disposition", "Scope", "Rationale", "Catalog_ID", "Decision"]
            write("P2-28_SOURCE_UNIT_DISPOSITIONS.csv", [{"Source_Unit_ID":f"L01-S01-C06-O{i:02d}","Source_Text":"Duty","Source_Span":"span","Disposition":"OBLIGATION","Scope":"APPLICABLE","Rationale":"duty","Catalog_ID":"L01-S01-C06","Decision":"ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION" if i<66 else ""} for i in range(1,86)], disp_fields)
            write("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv", [], ["Source_Unit_ID", "Atomic_Obligation_ID", "Verification_Case_ID"])
            write("P2-34_DESIGN_VERIFICATION_CASES.csv", [], ["Atomic_Obligation_ID", "Verification_Case_ID"])
            oracle_fields = ["Source_Unit_ID","Exact_Source_Reference","Disposition_Scope","Disposition_Rationale","Source_Specific_Oracle","Boundary_Failure_Criterion","Linked_Contract_ID","Linked_Case_ID","Dependency_Blocker","Status"]
            old = [{"Source_Unit_ID":f"L01-S01-C06-O{i:02d}","Exact_Source_Reference":"historical","Status":"ACCEPTED"} for i in range(46,66)]
            write("P2-28_SOURCE_SPECIFIC_ORACLE_REGISTER.csv", old, oracle_fields)
            (Path(tmp) / "PHASE2_STAGE1_AUTHORSHIP_FREEZE_2026-11-30.json").write_text(json.dumps({"status":"OWNER_RELEASED_STEP28_AUTHORSHIP_ONLY"}))
            before = {p.name:p.read_bytes() for p in Path(tmp).iterdir()}
            with patch.object(runner.builder, "read", side_effect=lambda key: reverse if key == "reverse" else []):
                for mode in ("--dry-run", "--author"):
                    with self.subTest(mode=mode), patch("builtins.print") as output:
                        self.assertEqual(runner.main([mode]), 2)
                    rendered = " ".join(str(args[0]) for args,_ in output.call_args_list)
                    self.assertIn("missing_source_specific_oracles", rendered)
                    for i in range(66,86): self.assertIn(f"L01-S01-C06-O{i:02d}", rendered)
            self.assertEqual(before, {p.name:p.read_bytes() for p in Path(tmp).iterdir()})

    def test_oracle_coverage_and_validation_guards(self):
        runner = load_runner("phase2_wave17")
        ids = [f"L01-S01-C06-O{i:02d}" for i in range(66,86)]
        reverse = [{"Obligation_ID":sid,"Verbatim_Catalog_Obligation_Unit":"Duty"} for sid in ids]
        dispositions = [{"Source_Unit_ID":sid,"Source_Text":"Duty","Disposition":"OBLIGATION","Scope":"APPLICABLE","Rationale":"duty","Decision":""} for sid in ids]
        historic = [{"Source_Unit_ID":f"L01-S01-C06-O{i:02d}","Status":"ACCEPTED"} for i in range(46,66)]
        reviewed_history = [{"Source_Unit_ID":r["Source_Unit_ID"],"Source_Text":"old","Decision":"ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"} for r in historic]
        dispositions += reviewed_history
        valid = [{"Source_Unit_ID":sid,"Exact_Source_Reference":"Duty","Disposition_Scope":"OBLIGATION/APPLICABLE","Disposition_Rationale":"duty","Source_Specific_Oracle":"Duty produces a measurable observable result.","Boundary_Failure_Criterion":"Duty fails closed","Linked_Contract_ID":sid,"Linked_Case_ID":f"P2-DV-{sid}","Dependency_Blocker":"dependency","Status":"DESIGN_SPECIFIED"} for sid in ids]
        batch = list(enumerate([{"Obligation_ID":sid} for sid in ids]))
        self.assertEqual(runner.validate_oracle_coverage(historic + valid, batch, reverse, dispositions), valid)
        checks = [
            (valid[:-1], "missing_source_specific_oracles"),
            (valid[:-1] + [dict(valid[-2])], "duplicate"),
            (valid + [dict(valid[-1], Source_Unit_ID="unexpected")], "unexpected"),
        ]
        for rows, message in checks:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError,message): runner.validate_oracle_coverage(rows,batch,reverse,dispositions)
        for field, value, message in (("Exact_Source_Reference","wrong","source/reference mismatch"),("Exact_Source_Reference","different from disposition","source/reference mismatch"),("Disposition_Rationale","","nonempty"),("Source_Specific_Oracle","","nonempty"),("Boundary_Failure_Criterion","","nonempty"),("Status","UNKNOWN","invalid oracle status"),("Status","ACCEPTED","cannot claim acceptance"),("Status","NOT_RUN","cannot claim execution"),("Source_Specific_Oracle","unrelated artefact","not grounded")):
            bad=[dict(row) for row in valid]
            bad[0][field]=value
            if field == "Source_Specific_Oracle" and value == "unrelated artefact": bad[0]["Status"]="DESIGN_SPECIFIED"
            with self.subTest(field=field,value=value), self.assertRaisesRegex(ValueError,message): runner.validate_oracle_coverage(bad,batch,reverse,dispositions)
        bad=[dict(row) for row in valid]; bad[0]["Source_Unit_ID"]=""
        with self.assertRaisesRegex(ValueError,"blank"): runner.validate_oracle_coverage(bad,batch,reverse,dispositions)
        returned=runner.validate_oracle_coverage(list(reversed(valid))+historic,batch,reverse,dispositions)
        self.assertEqual([row["Source_Unit_ID"] for row in returned],ids)

    def test_helper_writes_empty_csv_with_explicit_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"empty.csv"
            def write(rows, fields=None):
                with path.open("w",encoding="utf-8",newline="") as handle:
                    writer=csv.DictWriter(handle,fieldnames=fields if fields is not None else (list(rows[0]) if rows else []))
                    writer.writeheader(); writer.writerows(rows)
            write([], ["A","B"])
            self.assertEqual(path.read_bytes(),b"A,B\r\n")

    def test_oracle_row_scope_and_status_contracts(self):
        runner=load_runner("phase2_wave17")
        sid="L01-S01-C06-O66"
        src={"Obligation_ID":sid,"Verbatim_Catalog_Obligation_Unit":"Quality roles rely on controlled workflows."}
        disp={"Source_Unit_ID":sid,"Source_Text":src["Verbatim_Catalog_Obligation_Unit"],"Disposition":"OBLIGATION","Scope":"APPLICABLE"}
        oracle={"Status":"DESIGN_SPECIFIED","Source_Specific_Oracle":"Assert controlled workflow and required records are present.","Boundary_Failure_Criterion":"Missing record returns BLOCKED.","Linked_Contract_ID":sid,"Linked_Case_ID":"P2-DV-"+sid,"Disposition_Scope":"OBLIGATION/APPLICABLE"}
        self.assertIsNone(runner.validate_oracle(oracle,sid,src,disp,[],[]))
        self.assertIn("not grounded",runner.validate_oracle(dict(oracle,Source_Specific_Oracle="record provenance"),sid,src,disp,[],[]))
        self.assertIn("must not retain",runner.validate_oracle(dict(oracle,Status="BLOCKED",Dependency_Blocker="pending"),sid,src,disp,[{}],[]))

    def test_dynamic_batch_helpers_and_component_allocation(self):
        runner=load_runner("phase2_wave17")
        rows=[{"Obligation_ID":f"L01-S01-C06-O{i:02d}"} for i in range(40,67)]
        reviewed={f"L01-S01-C06-O{i:02d}" for i in range(40,46)}
        self.assertEqual([r["Obligation_ID"] for _,r in runner.next_uncovered(rows,reviewed)],[f"L01-S01-C06-O{i:02d}" for i in range(46,66)])
        self.assertEqual(runner.component_for({"Recommended_Primary_Component":"A-04"}),"NOT_ASSIGNED")
        wave16=load_runner("phase2_wave16")
        self.assertEqual([r["Obligation_ID"] for _,r in wave16.next_uncovered([{"Obligation_ID":"L01-S01-C06-O45"},{"Obligation_ID":"L01-S01-C06-O46"}],{"L01-S01-C06-O45"})],["L01-S01-C06-O46"])

if __name__ == "__main__":
    unittest.main()
