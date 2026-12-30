"""Focused integrity tests for the Phase 2 candidate generator."""
import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("phase2_builder", Path(__file__).with_name("build_phase2_closure.py"))
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


class Phase2WorkflowTests(unittest.TestCase):
    def test_pending_step30_allowlist_is_narrow_and_documented(self):
        validator_spec = importlib.util.spec_from_file_location("phase2_validator", Path(__file__).with_name("validate_phase2_closure.py"))
        validator = importlib.util.module_from_spec(validator_spec)
        validator_spec.loader.exec_module(validator)
        legitimate_c01 = {"Source_Unit_ID": "L01-S01-C01-O12", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        legitimate_wave12 = {"Source_Unit_ID": "L01-S01-C04-O18", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        legitimate_wave13_ids = {
            f"L01-S01-C04-O{n:02d}" for n in (19, 20, 21, 23, 24, 25, 26, 28, 30, 32, 34, 35, 36, 37)
        }
        legitimate_wave13 = [
            {"Source_Unit_ID": sid, "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "D02 C04 has no clause-level component/AT assignments; Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
            for sid in legitimate_wave13_ids
        ]
        arbitrary = {"Source_Unit_ID": "L01-S01-C04-O38", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "D02 C04 has no clause-level component/AT assignments; Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        trace_only = {"Source_Unit_ID": "L01-S01-C04-O22", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "D02 C04 has no clause-level component/AT assignments; Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        reviewed_wave14 = {"Source_Unit_ID": "L01-S01-C04-O39", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "D02 C04 has no clause-level component/AT assignments; Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        incomplete = {**legitimate_c01, "Acceptance": "NOT_ACCEPTED"}
        future = {"Source_Unit_ID": "L01-S01-C04-O99", "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
        self.assertTrue(validator.permits_pending_unassigned_component(legitimate_c01))
        self.assertTrue(validator.permits_pending_unassigned_component(legitimate_wave12))
        self.assertTrue(all(validator.permits_pending_unassigned_component(atom) for atom in legitimate_wave13))
        self.assertFalse(validator.permits_pending_unassigned_component(arbitrary))
        self.assertFalse(validator.permits_pending_unassigned_component(trace_only))
        self.assertTrue(validator.permits_pending_unassigned_component(reviewed_wave14))
        self.assertFalse(validator.permits_pending_unassigned_component(future))
        self.assertFalse(validator.permits_pending_unassigned_component(incomplete))
        self.assertEqual(legitimate_wave13_ids, validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS & legitimate_wave13_ids)
        self.assertNotIn(trace_only["Source_Unit_ID"], validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS)
        self.assertIn(reviewed_wave14["Source_Unit_ID"], validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS)
        self.assertNotIn(arbitrary["Source_Unit_ID"], validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS)
        wave15_applicable_ids = {f"L01-S01-C05-O{n:02d}" for n in (*range(16, 26), 27)} | {"L01-S01-C06-O05"}
        wave15_all_ids = {f"L01-S01-C05-O{n:02d}" for n in range(16, 31)} | {f"L01-S01-C06-O{n:02d}" for n in range(1, 6)}
        self.assertEqual(wave15_applicable_ids, validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS & wave15_applicable_ids)
        self.assertNotIn("L01-S01-C06-O01", validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS)
        self.assertNotIn("L01-S01-C06-O02", validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS)
        self.assertEqual(12, len(wave15_applicable_ids))
        self.assertEqual(wave15_applicable_ids, validator.UNASSIGNED_COMPONENT_PENDING_STEP30_IDS & wave15_all_ids)
        for sid in wave15_applicable_ids:
            valid = {"Source_Unit_ID": sid, "Primary_Component": "NOT_ASSIGNED", "Supporting_Components": "", "Issue": "Step 30 not started", "Decision": "DESIGNED", "Acceptance": "NOT_RUNTIME_ACCEPTED"}
            self.assertTrue(validator.permits_pending_unassigned_component(valid), sid)
            for field, value in (("Primary_Component", "A-01"), ("Supporting_Components", "A-02"), ("Issue", ""), ("Decision", "ACCEPTED"), ("Acceptance", "ACCEPTED")):
                self.assertFalse(validator.permits_pending_unassigned_component({**valid, field: value}), (sid, field))

    def test_wave13_and_wave14_population_candidates_and_reviewed_overlays_are_distinct(self):
        evidence = Path(__file__).resolve().parents[1] / "evidence/p2_01"
        def load(name):
            with (evidence / name).open(encoding="utf-8", newline="") as handle:
                return list(csv.DictReader(handle))
        applicable = {f"L01-S01-C04-O{n:02d}" for n in (19, 20, 21, 23, 24, 25, 26, 28, 30, 32, 34, 35, 36, 37)}
        trace_only = {f"L01-S01-C04-O{n:02d}" for n in (22, 27, 29, 31, 33, 38)}
        wave14_applicable = {"L01-S01-C04-O39", "L01-S01-C04-O40"} | {f"L01-S01-C05-O{n:02d}" for n in (2, 3, 6, 8, 10, 11, 13, 14)}
        wave14_trace_only = {f"L01-S01-C04-O{n:02d}" for n in (41, 42, 43)} | {f"L01-S01-C05-O{n:02d}" for n in (1, 4, 7, 9, 12, 15)}
        atoms_rows = load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")
        cases_rows = load("P2-34_DESIGN_VERIFICATION_CASES.csv")
        atoms = [row["Source_Unit_ID"] for row in atoms_rows]
        cases = [row["Atomic_Obligation_ID"] for row in cases_rows]
        self.assertEqual(len(atoms), len(set(atoms)))
        self.assertEqual(len(cases), len(set(cases)))
        for sid in applicable:
            self.assertEqual(atoms.count(sid), 1)
            self.assertEqual(cases.count(sid), 1)
        for name, key in (("P2-29_REVIEWED_ROW_OVERLAY.csv", "Atomic_Obligation_ID"), ("P2-34_REVIEWED_ROW_OVERLAY.csv", "Verification_Case_ID")):
            overlay_rows = load(name)
            overlay_ids = [row[key] for row in overlay_rows]
            for sid in applicable | wave14_applicable:
                mapped = sid if key == "Atomic_Obligation_ID" else f"P2-DV-{sid}"
                self.assertEqual(overlay_ids.count(mapped), 1, (name, mapped))
            for sid in wave14_trace_only:
                mapped = sid if key == "Atomic_Obligation_ID" else f"P2-DV-{sid}"
                self.assertNotIn(mapped, overlay_ids)
            self.assertEqual(len(overlay_ids), len(set(overlay_ids)))
        self.assertTrue(trace_only.isdisjoint(atoms))
        self.assertTrue(trace_only.isdisjoint(cases))
        for sid in wave14_applicable:
            self.assertEqual(atoms.count(sid), 1)
            self.assertEqual(cases.count(sid), 1)
        self.assertTrue(wave14_trace_only.isdisjoint(atoms))
        self.assertTrue(wave14_trace_only.isdisjoint(cases))

    def test_wave15_exact_dispositions_and_links(self):
        evidence = Path(__file__).resolve().parents[1] / "evidence/p2_01"
        def read(name):
            with (evidence / name).open(encoding="utf-8", newline="") as handle:
                return list(csv.DictReader(handle))
        applicable = {*(f"L01-S01-C05-O{n:02d}" for n in (*range(16, 26), 27)), "L01-S01-C06-O05"}
        trace = {"L01-S01-C05-O26", "L01-S01-C05-O28", "L01-S01-C05-O29", "L01-S01-C06-O02", "L01-S01-C06-O03"}
        na = {"L01-S01-C05-O30", "L01-S01-C06-O01", "L01-S01-C06-O04"}
        wave15_all_ids = {f"L01-S01-C05-O{n:02d}" for n in range(16, 31)} | {f"L01-S01-C06-O{n:02d}" for n in range(1, 6)}
        reviewed = {r["Source_Unit_ID"]: r for r in read("P2-28_REVIEWED_DECISION_OVERLAY.csv")}
        dispositions = {r["Source_Unit_ID"]: r for r in read("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")}
        atoms = {r["Source_Unit_ID"]: r for r in read("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
        cases = {r["Atomic_Obligation_ID"]: r for r in read("P2-34_DESIGN_VERIFICATION_CASES.csv")}
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "APPLICABLE"}, applicable)
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "TRACE_ONLY"}, trace)
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "NOT_APPLICABLE"}, na)
        self.assertEqual(len(applicable & atoms.keys()), 12)
        self.assertEqual(len(applicable & cases.keys()), 12)
        for sid in applicable:
            self.assertEqual(dispositions[sid]["Derived_Atomic_IDs"], sid)
            self.assertEqual(atoms[sid]["Verification_Case_ID"], cases[sid]["Verification_Case_ID"])
        contract_overlay = {r["Source_Unit_ID"] for r in read("P2-29_REVIEWED_ROW_OVERLAY.csv")}
        case_overlay = {r["Atomic_Obligation_ID"] for r in read("P2-34_REVIEWED_ROW_OVERLAY.csv")}
        for sid in trace|na:
            self.assertEqual(dispositions[sid]["Derived_Atomic_IDs"], "")
            self.assertNotIn(sid, atoms)
            self.assertNotIn(sid, cases)
            self.assertNotIn(sid, contract_overlay)
            self.assertNotIn(sid, case_overlay)
        self.assertEqual(reviewed["L01-S01-C05-O26"]["Disposition"], "CONTEXT_RATIONALE")
        self.assertEqual(reviewed["L01-S01-C06-O03"]["Disposition"], "CONTEXT_RATIONALE")
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "APPLICABLE"}, applicable)
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "TRACE_ONLY"}, trace)
        self.assertEqual({sid for sid in wave15_all_ids if reviewed[sid]["Scope"] == "NOT_APPLICABLE"}, na)
        self.assertEqual(len(applicable), 12)
        self.assertEqual(len(trace), 5)
        self.assertEqual(len(na), 3)

    def test_reviewed_verification_oracles_are_distinct_and_identity_linked(self):
        evidence = Path(__file__).resolve().parents[1] / "evidence/p2_01"
        def load(name):
            with (evidence / name).open(encoding="utf-8", newline="") as handle:
                return list(csv.DictReader(handle))
        cases = load("P2-34_DESIGN_VERIFICATION_CASES.csv")
        reviewed = {row["Source_Unit_ID"]: row for row in load("P2-28_REVIEWED_DECISION_OVERLAY.csv")}
        reviewed_ids = {sid for sid, row in reviewed.items() if row["Scope"] == "APPLICABLE"}
        selected = [row for row in cases if row["Atomic_Obligation_ID"] in reviewed_ids]
        self.assertEqual({row["Atomic_Obligation_ID"] for row in selected}, reviewed_ids)
        self.assertEqual(len(selected), len(reviewed_ids))
        self.assertEqual(len({row["Expected_Observable_Result"] for row in selected}), len(reviewed_ids))
        self.assertTrue(all(row["Execution_Status"] == "NOT_RUN" for row in selected))
        atom_by_id = {row["Atomic_Obligation_ID"]: row for row in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
        self.assertTrue(all(atom_by_id[row["Atomic_Obligation_ID"]]["Verification_Case_ID"] == row["Verification_Case_ID"] for row in selected))
        self.assertTrue(all(row["Atomic_Obligation_ID"] in row["Inputs"] for row in selected))
        self.assertTrue(all(reviewed[sid]["Derived_Atomic_IDs"] == sid for sid in reviewed_ids))
        self.assertEqual(reviewed["L01-S05-C07-O02"]["Scope"], "TRACE_ONLY")
        self.assertEqual(reviewed["L01-S05-C07-O02"]["Derived_Atomic_IDs"], "")
        self.assertNotIn("L01-S05-C07-O02", {row["Atomic_Obligation_ID"] for row in cases})
        wave3 = {sid for sid in reviewed_ids if sid == "L01-S04-C08-O03" or sid.startswith("L01-S05-C0")}
        for row in selected:
            if row["Atomic_Obligation_ID"] in wave3:
                self.assertIn(row["Atomic_Obligation_ID"], row["Expected_Observable_Result"])

    def test_phase2_batch_four_decisions_and_dependent_design_are_preserved(self):
        evidence = Path(__file__).resolve().parents[1] / "evidence/p2_01"
        def load(name):
            with (evidence / name).open(encoding="utf-8", newline="") as handle:
                return list(csv.DictReader(handle))
        rows = load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")
        overlay = load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
        reviewed = {row["Source_Unit_ID"]: row for row in overlay}
        self.assertGreaterEqual(len(reviewed), 12)
        c01_c03 = {f"L01-S02-C0{clause}-O0{unit}" for clause in range(1, 4) for unit in range(1, 3)}
        batch = {f"L01-S02-C0{clause}-O0{unit}" for clause in range(4, 7) for unit in range(1, 3)}
        self.assertTrue(c01_c03 <= reviewed.keys())
        self.assertEqual(batch, {key for key in reviewed if key in batch})
        self.assertTrue(all(row["Source_Text"] for row in rows if row["Source_Unit_ID"] in batch))
        self.assertTrue(all(row["Rationale"] for row in overlay if row["Source_Unit_ID"] in batch))
        dispositions = {row["Source_Unit_ID"]: row for row in rows}
        self.assertTrue(all(dispositions[key]["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION" for key in c01_c03 | batch))
        atoms = {row["Source_Unit_ID"]: row for row in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv") if row["Source_Unit_ID"] in batch}
        cases = {row["Atomic_Obligation_ID"]: row for row in load("P2-34_DESIGN_VERIFICATION_CASES.csv") if row["Catalog_ID"] in {f"L01-S02-C0{n}" for n in range(4, 7)}}
        self.assertEqual(set(atoms), batch)
        self.assertEqual(set(cases), batch)
        for source_id in batch:
            atom = atoms[source_id]
            case = cases[source_id]
            self.assertEqual(atom["Verification_Case_ID"], case["Verification_Case_ID"])
            self.assertGreater(len(case["Expected_Observable_Result"]), 120)
            self.assertNotEqual(case["Expected_Observable_Result"], "EXPECTED")
            self.assertEqual(case["Execution_Status"], "NOT_RUN")
            self.assertEqual(case["Acceptance"], "NOT_ACCEPTED")

    def test_reviewed_overlay_survives_regeneration_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temp:
            old_out = builder.OUT
            builder.OUT = Path(temp)
            try:
                target = builder.OUT / "dispositions.csv"
                rows = [{"Source_Unit_ID": "x", "Source_Text": "محدودیت", "Source_Span": "span", "Forward_ID": "", "Forward_Relationship": "", "D02_Status_Preserved": "", "Derived_Atomic_IDs": "", "Disposition": "OBLIGATION",
                         "Scope": "APPLICABLE", "Rationale": "reviewed", "Decision": "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION",
                         "Work": "DONE", "Check": "RECORDED", "Maturity": "DESIGN", "Acceptance": "NOT_ACCEPTED",
                         "Currency": "CURRENT", "Issue": "NONE"}]
                builder.write_csv(target, [{**rows[0], "Source_Text": "محدودیت"}])
                overlay = builder.OUT / "P2-28_REVIEWED_DECISION_OVERLAY.csv"
                builder.write_csv(overlay, rows)
                generated = [{**rows[0], "Disposition": "CONTEXT_RATIONALE", "Rationale": "generated"}]
                result = builder.reviewed_overlay(target, "Source_Unit_ID", generated)
                self.assertEqual(result[0]["Rationale"], "reviewed")
                first = overlay.read_bytes()
                builder.reviewed_overlay(target, "Source_Unit_ID", [{**rows[0]}])
                self.assertEqual(overlay.read_bytes(), first)
                source = builder.OUT / "source.csv"
                builder.write_csv(source, [{"Source_Text": "محدودیت"}])
                with source.open(encoding="utf-8", newline="") as handle:
                    reread = list(csv.DictReader(handle))
                self.assertEqual(reread[0]["Source_Text"], "محدودیت")
            finally:
                builder.OUT = old_out

    def test_conflicting_duplicate_review_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            old_out = builder.OUT
            builder.OUT = Path(temp)
            try:
                fields = ["Source_Unit_ID", "Disposition", "Scope", "Rationale", "Decision", "Work", "Check", "Maturity", "Acceptance", "Currency", "Issue"]
                base = dict.fromkeys(fields, ""); base.update(Source_Unit_ID="x", Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", Rationale="a")
                other = {**base, "Rationale": "b"}
                builder.write_csv(builder.OUT / "P2-28_REVIEWED_DECISION_OVERLAY.csv", [base, other], fields)
                with self.assertRaises(ValueError):
                    builder.reviewed_overlay(builder.OUT / "out.csv", "Source_Unit_ID", [{**base}])
            finally:
                builder.OUT = old_out

    def test_population_matches_declared_source_ids(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        source = read('P2-28_SOURCE_UNIT_DISPOSITIONS.csv')
        atoms = read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')
        cases = read('P2-34_DESIGN_VERIFICATION_CASES.csv')
        self.assertEqual(len(source), len(builder.read('reverse')))
        declared = {a for row in source for a in row['Derived_Atomic_IDs'].split(';') if a}
        self.assertEqual(declared, {row['Atomic_Obligation_ID'] for row in atoms})
        self.assertEqual(declared, {row['Atomic_Obligation_ID'] for row in cases})

    def test_every_reviewed_applicable_atom_has_exactly_one_linked_case(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        reviewed = {r['Source_Unit_ID']: r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv')}
        applicable = {sid for sid, r in reviewed.items() if r['Scope'] == 'APPLICABLE'}
        atoms = {r['Atomic_Obligation_ID']: r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
        cases = {r['Atomic_Obligation_ID']: r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv')}
        self.assertTrue(applicable <= atoms.keys())
        self.assertTrue(applicable <= cases.keys())
        for sid in applicable:
            self.assertEqual(atoms[sid]['Source_Unit_ID'], sid)
            self.assertEqual(atoms[sid]['Verification_Case_ID'], cases[sid]['Verification_Case_ID'])
            if sid == 'L01-S04-C08-O03' or sid.startswith('L01-S05-C0'):
                self.assertIn('fixture_hash=SHA256(fixture)', atoms[sid]['Outputs_State'])
                self.assertIn('fixture_hash=SHA256(fixture)', cases[sid]['Expected_Observable_Result'])
            self.assertEqual(cases[sid]['Execution_Status'], 'NOT_RUN')

    def test_reviewed_non_applicable_source_has_no_dependent_atom_or_case(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        reviewed = {r['Source_Unit_ID']: r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv')}
        atoms = {r['Atomic_Obligation_ID']: r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
        cases = {r['Atomic_Obligation_ID']: r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv')}
        for sid, row in reviewed.items():
            if row['Scope'] != 'APPLICABLE':
                self.assertFalse(row['Derived_Atomic_IDs'], sid)
                self.assertNotIn(sid, atoms, sid)
                self.assertNotIn(sid, cases, sid)
            else:
                self.assertEqual(row['Derived_Atomic_IDs'], sid)
                self.assertIn(sid, atoms)
                self.assertIn(sid, cases)

    def test_wave5_catalog_order_sources_and_unassigned_component_gap(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        reviewed = {r['Source_Unit_ID']: r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv')}
        expected = {f'L01-S01-C01-O{n:02d}' for n in range(12, 32)}
        self.assertTrue(expected <= reviewed.keys())
        atoms = {r['Atomic_Obligation_ID']: r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
        cases = {r['Atomic_Obligation_ID']: r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv')}
        for sid in expected:
            decision = reviewed[sid]
            if decision['Scope'] == 'APPLICABLE':
                self.assertEqual(decision['Derived_Atomic_IDs'], sid)
                self.assertEqual(atoms[sid]['Primary_Component'], 'NOT_ASSIGNED')
                self.assertIn('component register: zero C01 assignments', decision['Rationale'])
                self.assertEqual(atoms[sid]['Verification_Case_ID'], cases[sid]['Verification_Case_ID'])
                self.assertEqual(cases[sid]['Execution_Status'], 'NOT_RUN')
                self.assertEqual(cases[sid]['Acceptance'], 'NOT_ACCEPTED')
            else:
                self.assertEqual(decision['Scope'], 'TRACE_ONLY')
                self.assertEqual(decision['Derived_Atomic_IDs'], '')

    def test_csv_quoting_and_utf8(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'quotes.csv'
            value = 'پروفسور, "quoted"\nsecond line'
            builder.write_csv(path, [{'text': value}])
            with path.open(encoding='utf-8', newline='') as handle:
                self.assertEqual(list(csv.DictReader(handle))[0]['text'], value)

    def test_wave5_sources_have_exact_dispositions_and_unassigned_c01_responsibility(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        overlay = {r['Source_Unit_ID']: r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv')}
        expected = {f'L01-S01-C01-O{n:02d}' for n in range(32, 52)}
        self.assertTrue(expected <= overlay.keys())
        self.assertEqual({sid for sid in expected if overlay[sid]['Scope'] == 'TRACE_ONLY'},
                         {'L01-S01-C01-O41', 'L01-S01-C01-O47'})
        atoms = {r['Source_Unit_ID']: r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
        cases = {r['Atomic_Obligation_ID']: r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv')}
        for sid in expected:
            decision = overlay[sid]
            if decision['Scope'] == 'APPLICABLE':
                self.assertEqual(decision['Derived_Atomic_IDs'], sid)
                self.assertEqual(atoms[sid]['Primary_Component'], 'NOT_ASSIGNED')
                self.assertEqual(atoms[sid]['Supporting_Components'], '')
                self.assertEqual(atoms[sid]['Verification_Case_ID'], cases[sid]['Verification_Case_ID'])
                self.assertEqual(cases[sid]['Execution_Status'], 'NOT_RUN')
                self.assertEqual(cases[sid]['Acceptance'], 'NOT_ACCEPTED')
            else:
                self.assertEqual(decision['Derived_Atomic_IDs'], '')
                self.assertNotIn(sid, atoms)
                self.assertNotIn(sid, cases)
        self.assertTrue(all(row['Primary_Component'] == 'NOT_ASSIGNED'
                            for sid, row in atoms.items() if sid.startswith('L01-S01-C01-')))

    def test_wave7_c02_recommendations_and_trace_only_rows_are_reconciled(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        reviewed = {r['Source_Unit_ID']: r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv')}
        batch = {f'L01-S01-C02-O{n:02d}' for n in range(1, 21)}
        self.assertTrue(batch <= reviewed.keys())
        self.assertEqual({sid for sid in batch if reviewed[sid]['Scope'] == 'TRACE_ONLY'},
                         {'L01-S01-C02-O01', 'L01-S01-C02-O15', 'L01-S01-C02-O20'})
        atoms = {r['Source_Unit_ID']: r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
        cases = {r['Atomic_Obligation_ID']: r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv')}
        for sid in batch - {'L01-S01-C02-O01', 'L01-S01-C02-O15', 'L01-S01-C02-O20'}:
            atom, case = atoms[sid], cases[sid]
            self.assertEqual(atom['Primary_Component'], 'A-04')
            self.assertEqual(set(atom['Supporting_Components'].split(';')), {'A-01', 'A-02', 'A-09', 'A-14'})
            self.assertEqual(atom['Verification_Case_ID'], case['Verification_Case_ID'])
            self.assertEqual(case['Execution_Status'], 'NOT_RUN')
            self.assertEqual(case['Acceptance'], 'NOT_ACCEPTED')
        for sid in {'L01-S01-C02-O01', 'L01-S01-C02-O15', 'L01-S01-C02-O20'}:
            self.assertNotIn(sid, atoms)
            self.assertNotIn(sid, cases)

    def test_wave10_trigger_may_be_source_specific_without_repeating_id(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        with (evidence / 'P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv').open(encoding='utf-8', newline='') as handle:
            atoms = {r['Atomic_Obligation_ID']: r for r in csv.DictReader(handle)}
        batch = [f'L01-S01-C02-O{n:02d}' for n in range(61, 81) if n not in {63, 70, 78}]
        self.assertEqual(len(batch), 17)
        self.assertTrue(all(atoms[sid]['Trigger'].strip() for sid in batch))
        self.assertTrue(all(sid in atoms[sid]['Inputs'] for sid in batch))
        self.assertTrue(any(sid not in atoms[sid]['Trigger'] for sid in batch))

    def test_wave16_exact_membership_classifications_and_step30_state(self):
        evidence = Path(__file__).resolve().parents[1] / 'evidence/p2_01'
        def read(name):
            with (evidence / name).open(encoding='utf-8', newline='') as handle:
                return list(csv.DictReader(handle))
        ids = {f'L01-S01-C06-O{n:02d}' for n in range(6, 26)}
        applicable = {f'L01-S01-C06-O{n:02d}' for n in range(7, 10)} | {f'L01-S01-C06-O{n:02d}' for n in range(11, 25)}
        trace = {'L01-S01-C06-O10', 'L01-S01-C06-O25'}
        not_applicable = {'L01-S01-C06-O06'}
        overlay_rows = [r for r in read('P2-28_REVIEWED_DECISION_OVERLAY.csv') if r['Source_Unit_ID'] in ids]
        self.assertEqual(len(overlay_rows), 20)
        overlay = {r['Source_Unit_ID']: r for r in overlay_rows}
        self.assertEqual(set(overlay), ids)
        self.assertEqual({sid for sid, r in overlay.items() if r['Scope'] == 'APPLICABLE'}, applicable)
        self.assertEqual({sid for sid, r in overlay.items() if r['Scope'] == 'TRACE_ONLY'}, trace)
        self.assertEqual({sid for sid, r in overlay.items() if r['Scope'] == 'NOT_APPLICABLE'}, not_applicable)
        self.assertEqual(overlay['L01-S01-C06-O06']['Disposition'], 'HEADING')
        self.assertIn('Catalog paragraph 224 heading A. Scientific Scope — Molecule-to-Market Lifecycle', overlay['L01-S01-C06-O06']['Rationale'])
        self.assertIn('D02 reverse row 239', overlay['L01-S01-C06-O06']['Source_Span'])
        dispositions = {r['Source_Unit_ID']: r for r in read('P2-28_SOURCE_UNIT_DISPOSITIONS.csv') if r['Source_Unit_ID'] in ids}
        self.assertEqual(dispositions['L01-S01-C06-O06']['Disposition'], 'HEADING')
        self.assertIn('paragraph 224', dispositions['L01-S01-C06-O06']['Rationale'])
        for sid in ids:
            row = overlay[sid]
            expected_row = 233 + int(sid[-2:])
            self.assertIn(f'D02 reverse row {expected_row}', row['Source_Span'])
            self.assertEqual(row['Scope'], 'TRACE_ONLY' if sid in trace else ('NOT_APPLICABLE' if sid in not_applicable else 'APPLICABLE'))
        atoms = [r for r in read('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv') if r['Source_Unit_ID'] in ids]
        cases = [r for r in read('P2-34_DESIGN_VERIFICATION_CASES.csv') if r['Atomic_Obligation_ID'] in ids]
        self.assertEqual(len(atoms), 17)
        self.assertEqual(len(cases), 17)
        self.assertEqual({r['Atomic_Obligation_ID'] for r in atoms}, applicable)
        self.assertEqual({r['Atomic_Obligation_ID'] for r in cases}, applicable)
        self.assertEqual(len({r['Atomic_Obligation_ID'] for r in atoms}), 17)
        self.assertEqual(len({r['Atomic_Obligation_ID'] for r in cases}), 17)
        for atom in atoms:
            sid = atom['Source_Unit_ID']
            self.assertEqual(atom['Atomic_Obligation_ID'], sid)
            self.assertEqual(atom['Primary_Component'], 'NOT_ASSIGNED')
            self.assertEqual(atom['Supporting_Components'], '')
            self.assertIn('Step 30 not started', atom['Issue'])
            self.assertEqual(atom['Decision'], 'DESIGNED')
            self.assertEqual(atom['Acceptance'], 'NOT_RUNTIME_ACCEPTED')
            self.assertEqual(atom['Verification_Case_ID'], 'P2-DV-' + sid)
        self.assertEqual(len({r['Expected_Observable_Result'] for r in cases}), 17)
        self.assertTrue(all(r['Execution_Status'] == 'NOT_RUN' and r['Acceptance'] == 'NOT_ACCEPTED' for r in cases))


if __name__ == "__main__":
    unittest.main()
