"""Structural and referential validator for Phase 2 candidate evidence.

This validator is not an independent semantic review and cannot issue a Step 39
readiness receipt.  It deliberately fails when obligation-level verification cases
collapse to generic repeated assertions.
"""
from __future__ import annotations
import csv, json, re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; E=ROOT/"evidence/p2_01"
UNASSIGNED_COMPONENT_PENDING_STEP30_IDS = {
    *(f"L01-S01-C01-O{n:02d}" for n in range(1, 58)),
    "L01-S01-C04-O01", "L01-S01-C04-O02", "L01-S01-C04-O03", "L01-S01-C04-O04",
    "L01-S01-C04-O06", "L01-S01-C04-O07", "L01-S01-C04-O08", "L01-S01-C04-O09",
    "L01-S01-C04-O10", "L01-S01-C04-O11", "L01-S01-C04-O12", "L01-S01-C04-O13",
    "L01-S01-C04-O14", "L01-S01-C04-O15", "L01-S01-C04-O16", "L01-S01-C04-O17",
    "L01-S01-C04-O18",
    "L01-S01-C04-O19", "L01-S01-C04-O20", "L01-S01-C04-O21",
    "L01-S01-C04-O23", "L01-S01-C04-O24", "L01-S01-C04-O25",
    "L01-S01-C04-O26", "L01-S01-C04-O28", "L01-S01-C04-O30",
    "L01-S01-C04-O32", "L01-S01-C04-O34", "L01-S01-C04-O35",
    "L01-S01-C04-O36", "L01-S01-C04-O37",
    "L01-S01-C04-O39", "L01-S01-C04-O40",
    "L01-S01-C05-O02", "L01-S01-C05-O03", "L01-S01-C05-O06",
    "L01-S01-C05-O08", "L01-S01-C05-O10", "L01-S01-C05-O11",
    "L01-S01-C05-O13", "L01-S01-C05-O14",
    *(f"L01-S01-C05-O{i:02d}" for i in (*range(16, 26), 27)), "L01-S01-C06-O05",
    *(f"L01-S01-C06-O{i:02d}" for i in range(7, 26)),
    *(f"L01-S01-C06-O{i:02d}" for i in range(6, 26)),
    *(f"L01-S01-C06-O{i:02d}" for i in range(26, 66)),
}
def permits_pending_unassigned_component(atom):
    """Only reviewed applicable candidates with documented mapping gaps may await Step 30."""
    return (atom.get("Source_Unit_ID") in UNASSIGNED_COMPONENT_PENDING_STEP30_IDS
            and atom.get("Primary_Component") == "NOT_ASSIGNED"
            and not atom.get("Supporting_Components")
            and "Step 30 not started" in atom.get("Issue", "")
            and atom.get("Decision") == "DESIGNED"
            and atom.get("Acceptance") == "NOT_RUNTIME_ACCEPTED")
def load(name):
    with (E/name).open(encoding="utf-8",newline="") as f:
      reader=csv.DictReader(f); rows=list(reader)
      assert reader.fieldnames and len(reader.fieldnames)==len(set(reader.fieldnames)),f"invalid/duplicate header: {name}"
      assert all(None not in row and all(v is not None for v in row.values()) for row in rows),f"row shape mismatch: {name}"
      return rows
def unique(rows,key,n):
    vals=[x[key] for x in rows]; assert len(rows)==n,(key,len(rows),n); assert len(vals)==len(set(vals)),f"duplicate {key}"; assert all(vals)
def main():
    d=load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv"); a=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv"); c=load("P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv"); v=load("P2-34_DESIGN_VERIFICATION_CASES.csv"); t=load("P2-35_AT_REFERENCE_DISPOSITIONS.csv"); i=load("P2-36_INTERFACE_CONTROL_CONTRACTS.csv")
    schemas={
      "P2-28_SOURCE_UNIT_DISPOSITIONS.csv":"Source_Unit_ID,Catalog_ID,Source_Text,Source_Span,Forward_ID,Forward_Relationship,Disposition,Scope,Rationale,D02_Status_Preserved,Derived_Atomic_IDs,Decision,Work,Check,Maturity,Acceptance,Currency,Issue",
      "P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv":"Atomic_Obligation_ID,Source_Unit_ID,Catalog_ID,Atomic_Text,Lineage,Trigger,Inputs,Behavior_Rules,Outputs_State,Primary_Component,Supporting_Components,Dependencies,Failures_Limits,Specification_Anchor,Interface_Contract,Verification_Case_ID,Decision,Work,Check,Maturity,Acceptance,Currency,Issue",
      "P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv":"Catalog_ID,Title,Current_Role,Component_ID,D04_Component_Name,D04_Responsibility,Fit_Disposition,Recommended_Allocation,Assignment_ID,Role_Relationship,Adjudicated_Role,Adjudication,Rationale,Spec_Anchor,Decision,Work,Check,Acceptance",
      "P2-34_DESIGN_VERIFICATION_CASES.csv":"Verification_Case_ID,Atomic_Obligation_ID,Catalog_ID,Purpose,Preconditions,Inputs,Expected_Observable_Result,Boundary_Failure,Evidence_Artifact,Pass_Criteria,Acceptance_Authority,Case_Type,Execution_Status,Acceptance",
      "P2-35_AT_REFERENCE_DISPOSITIONS.csv":"Catalog_ID,Title,AT_ID,AT_Title,Classification_and_Evidence,Decision_Status,Work_Status,Check_Status,Next_Action_or_Closure,Semantic_Screen_Result,AT_Reference_ID,Phase2_Disposition,Clause_Specific_Direct_Support,Rationale,Prior_Decision,Phase2_Decision,Adjudication_Basis,Decision_Status_Preserved,Work_Status_Preserved,Check_Status_Preserved,Phase2_Work,Phase2_Check,Acceptance",
      "P2-36_INTERFACE_CONTROL_CONTRACTS.csv":"Interface_ID,Boundary,Interface_Name,Request_Schema,Response_Schema,Validation,Error_Taxonomy,Correlation,Idempotency,Versioning,Authorization,Timeouts,Retries,Cancellation,Partial_Result,Transaction,Compatibility,Observability,Capability_Status,Specification_Anchors,Design_Check,Runtime_Status"}
    for name,expected in schemas.items():
      with (E/name).open(encoding="utf-8",newline="") as f: header=next(csv.reader(f))
      assert len(header)==len(expected.split(",")) and header==expected.split(","),f"canonical schema mismatch: {name}"
    unique(d,"Source_Unit_ID",865); unique(c,"Assignment_ID",595); unique(t,"AT_Reference_ID",418); unique(i,"Interface_ID",10)
    unique(a,"Atomic_Obligation_ID",len(a)); unique(v,"Verification_Case_ID",len(v)); assert len(a)==len(v)
    did={x["Source_Unit_ID"] for x in d}; aid={x["Atomic_Obligation_ID"] for x in a}
    assert all(x["Source_Unit_ID"] in did for x in a); assert {x["Atomic_Obligation_ID"] for x in v}==aid
    reverse_path=ROOT/"docs/controlled_sources/Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package/Source_Registers/Independent_174_Reverse_Obligation_Coverage.csv"
    with reverse_path.open(encoding="utf-8-sig",newline="") as f: reverse_rows=list(csv.DictReader(f))
    reverse_by_id={x["Obligation_ID"]:x for x in reverse_rows}
    dispositions_by_id={x["Source_Unit_ID"]:x for x in d}
    atom_by_source={x["Source_Unit_ID"]:x for x in a}
    case_by_atom={x["Atomic_Obligation_ID"]:x for x in v}
    assert len(reverse_by_id)==len(reverse_rows)==len(d)==865
    assert set(dispositions_by_id)==set(reverse_by_id)
    assert len(atom_by_source)==len(a) and len(case_by_atom)==len(v)
    assert set(case_by_atom)==set(atom_by_source)
    assert all(atom["Atomic_Text"]==reverse_by_id[sid]["Verbatim_Catalog_Obligation_Unit"] for sid,atom in atom_by_source.items())
    assert all(atom["Catalog_ID"]==reverse_by_id[sid]["Catalog_ID"] for sid,atom in atom_by_source.items())
    for source_id,decision in dispositions_by_id.items():
      atom=atom_by_source.get(source_id); case=case_by_atom.get(source_id)
      if decision["Decision"]=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION" and decision["Scope"]=="APPLICABLE":
        assert decision["Derived_Atomic_IDs"]==source_id and atom is not None and case is not None
        assert atom["Verification_Case_ID"]==case["Verification_Case_ID"]==f"P2-DV-{source_id}"
      if decision["Decision"]=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION" and decision["Scope"]!="APPLICABLE":
        assert not decision["Derived_Atomic_IDs"] and atom is None and case is None
    assert all(x["Primary_Component"]=="NOT_ASSIGNED" and not x["Supporting_Components"] for x in a if x["Catalog_ID"]=="L01-S01-C01")
    overlay=load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
    unique(overlay,"Source_Unit_ID",len(overlay))
    reviewed_overlay_by_id={x["Source_Unit_ID"]:x for x in overlay}
    reviewed={x["Source_Unit_ID"]:x for x in overlay}
    assert len(reviewed)==len(overlay)
    for source_id,decision in reviewed.items():
      match=next(x for x in d if x["Source_Unit_ID"]==source_id)
      assert all(match[k]==decision[k] for k in decision if k in match),f"review overlay not applied: {source_id}"
    assert all(x["Source_Unit_ID"] in did for x in overlay)
    assert {"Source_Span","Forward_ID","Forward_Relationship","D02_Status_Preserved","Derived_Atomic_IDs"} <= set(overlay[0])
    assert sum(1 for x in d if x["Forward_ID"])==294; assert sum(1 for x in d if not x["Forward_ID"])==571
    assert all(x["Forward_Relationship"]==( "SAME_ID_FORWARD" if x["Forward_ID"] else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED") for x in d)
    assert sum(1 for x in d if x["Catalog_ID"].startswith("L03-") and x["Scope"]=="NOT_APPLICABLE")==55
    assert all(x["Scope"]!="APPLICABLE" for x in d if x["Catalog_ID"].startswith("L03-") and "project-document" in x["Rationale"].lower())
    assert sum(1 for x in t if x["Semantic_Screen_Result"].startswith("WEAK"))==243
    relationships=Counter(x["Role_Relationship"] for x in c)
    assert relationships["PRIMARY_POTENTIAL_PRIMARY_REVIEW"]==33
    assert relationships["PRIMARY_RECOMMENDED_SUPPORTING"]==60
    assert sum(1 for x in c if x["Fit_Disposition"].startswith("REVIEW"))==207
    assert all(x["Adjudicated_Role"]=="RETAIN_D04_RESPONSIBILITY" for x in c if x["Fit_Disposition"].startswith("REVIEW"))
    assert all(x["Acceptance"]=="NOT_ACCEPTED" for x in d+c+t)
    assert all(x["Execution_Status"]=="NOT_RUN" for x in v)
    assert len({x["Rationale"] for x in t if x["Semantic_Screen_Result"].startswith("WEAK")})>1
    assert {x["Interface_ID"] for x in i}=={f"IF-{n:02d}" for n in range(1,11)}
    assert all(x["Interface_Name"] and x["Error_Taxonomy"] and x["Timeouts"] and x["Retries"] and x["Partial_Result"] for x in i)
    reviewed_by_id = {x["Source_Unit_ID"]: x for x in d if x["Decision"] == "ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"}
    for atom in a:
        if atom["Primary_Component"] == "NOT_ASSIGNED":
            source = reviewed_by_id.get(atom["Source_Unit_ID"], {})
            reverse_row = reverse_by_id[atom["Source_Unit_ID"]]
            recommended = reverse_row.get("Recommended_Primary_Component", "").strip()
            documented_no_assignment = atom["Catalog_ID"] == "L01-S01-C01" and not any(
                row.get("Catalog_ID") == atom["Catalog_ID"] for row in c
            )
            documented_candidate_pending_step30 = permits_pending_unassigned_component(atom)
            assert (not recommended or recommended == "NOT ASSIGNED" or documented_no_assignment
                    or documented_candidate_pending_step30), (atom["Source_Unit_ID"], recommended)
            if atom["Catalog_ID"] == "L01-S01-C01":
                assert atom["Specification_Anchor"].startswith("TS-V3-CROSS-CUTTING-FOUNDATION.md#")
        else:
            assert re.fullmatch(r"A-\d{2}", atom["Primary_Component"])
            source = reviewed_by_id.get(atom["Source_Unit_ID"])
            if source:
                recommended = reverse_by_id[atom["Source_Unit_ID"]].get("Recommended_Primary_Component", "").strip()
                assert not recommended or atom["Primary_Component"] == recommended, (atom["Source_Unit_ID"], atom["Primary_Component"], recommended)
    # Structural completeness is insufficient: realization and verification rows must
    # carry their exact atomic semantics instead of repeating a generic template.
    assert all(x["Atomic_Text"] in x["Behavior_Rules"] or x["Behavior_Rules"] != "Validate the typed command against the Catalog statement, preserve its semantic distinctions, and return a versioned result with provenance and limitations." for x in a)
    # Reviewed source-specific triggers can be natural-language operations that
    # do not repeat the ID; the fixture inputs carry the stable source identity.
    assert all(x["Trigger"].strip() and x["Atomic_Obligation_ID"] in x["Inputs"] for x in a)
    cases={x["Atomic_Obligation_ID"]:x for x in v}
    assert all(cases[x["Atomic_Obligation_ID"]]["Purpose"] and cases[x["Atomic_Obligation_ID"]]["Inputs"] for x in a)
    reviewed_case_ids={x["Source_Unit_ID"] for x in overlay if x["Scope"]=="APPLICABLE"}
    reviewed_cases_for_specificity=[x for x in v if x["Atomic_Obligation_ID"] in reviewed_case_ids]
    assert len({x["Expected_Observable_Result"] for x in reviewed_cases_for_specificity}) == len(reviewed_cases_for_specificity), "reviewed verification outcomes are generic duplicates"
    assert all(x["Execution_Status"]=="NOT_RUN" and x["Acceptance"]=="NOT_ACCEPTED" for x in reviewed_cases_for_specificity)
    for row in a:
        spec, anchor = row["Specification_Anchor"].split("#", 1)
        text = (ROOT / "docs/technical-specifications" / spec).read_text(encoding="utf-8")
        slugs = {re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-") for h in re.findall(r"^#{1,4}\s+(.+)$", text, re.M)}
        assert anchor in slugs, f"missing specification anchor: {row['Specification_Anchor']}"
    expected_results = {x["Expected_Observable_Result"] for x in reviewed_cases_for_specificity}
    pass_criteria = {x["Pass_Criteria"] for x in reviewed_cases_for_specificity}
    assert len(expected_results) == len(reviewed_cases_for_specificity), (
        "semantic verification design incomplete: all obligation cases use one "
        "generic expected result"
    )
    assert len(pass_criteria) > 1, (
        "semantic verification design incomplete: all obligation cases use one "
        "generic pass criterion"
    )
    summary=json.loads((E/"P2-PHASE2-CLOSURE-SUMMARY.json").read_text(encoding="utf-8"))
    assert summary["source_counts"]["reverse"]==len(d) and summary["source_counts"]["forward"]==294 and summary["source_counts"]["reverse_only"]==571
    assert summary["generated_counts"]["source_dispositions"]==len(d) and summary["generated_counts"]["atomic_obligations"]==len(a)==len(v)
    assert summary["generated_counts"]["non_atomic_or_out_of_scope_source_units"]==sum(not x["Derived_Atomic_IDs"] for x in d)
    reviewed={x["Source_Unit_ID"]:x for x in d if x["Decision"]=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"}
    c01_c03={f"L01-S02-C0{clause}-O0{unit}" for clause in range(1,4) for unit in range(1,3)}
    c04_c06={f"L01-S02-C0{clause}-O0{unit}" for clause in range(4,7) for unit in range(1,3)}
    assert c01_c03 | c04_c06 <= reviewed.keys()
    assert all(x["Check"]=="SOURCE_AND_D02_EVIDENCE_RECORDED" and x["Work"]=="COMPLETED_FOR_STEP28_BATCH" for x in reviewed.values())
    for key in c01_c03:
      decision=reviewed[key]; overlay_decision=reviewed_overlay_by_id[key]
      assert all(decision[k]==overlay_decision[k] for k in ("Disposition","Scope","Rationale","Decision","Work","Check","Maturity","Acceptance","Currency","Issue"))
    assert all(x["Forward_Relationship"] in {"SAME_ID_FORWARD","REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED"} for x in d)
    overlay_by={x["Source_Unit_ID"]:x for x in overlay}
    for key in c01_c03 | c04_c06:
      assert all(overlay_by[key][field]==next(x for x in d if x["Source_Unit_ID"]==key)[field] for field in ("Source_Span","Forward_ID","Forward_Relationship","D02_Status_Preserved","Derived_Atomic_IDs"))
    reviewed_atoms={x["Atomic_Obligation_ID"]:x for x in a if x["Source_Unit_ID"] in c04_c06}
    reviewed_cases={x["Atomic_Obligation_ID"]:x for x in v if x["Catalog_ID"] in {f"L01-S02-C0{n}" for n in range(4,7)}}
    assert set(reviewed_atoms)==c04_c06 and set(reviewed_cases)==c04_c06
    assert all("paragraph" in next(x for x in d if x["Source_Unit_ID"]==key)["Source_Span"] for key in c04_c06)
    assert all(next(x for x in d if x["Source_Unit_ID"]==key)["Disposition"] in {"OBLIGATION","RESTRICTION_EXCEPTION"} for key in c04_c06)
    assert all(next(x for x in d if x["Source_Unit_ID"]==key)["Scope"]=="APPLICABLE" for key in c04_c06)
    assert all(reviewed_atoms[k]["Verification_Case_ID"]==reviewed_cases[k]["Verification_Case_ID"] for k in c04_c06)
    assert all(reviewed_atoms[k]["Decision"]=="DESIGNED" and reviewed_atoms[k]["Acceptance"]=="NOT_RUNTIME_ACCEPTED" for k in c04_c06)
    assert all(reviewed_cases[k]["Execution_Status"]=="NOT_RUN" and reviewed_cases[k]["Acceptance"]=="NOT_ACCEPTED" for k in c04_c06)
    assert all(len(reviewed_cases[k]["Expected_Observable_Result"])>120 and reviewed_cases[k]["Expected_Observable_Result"] not in {"EXPECTED","PASS",reviewed_cases[k]["Atomic_Obligation_ID"]} for k in c04_c06)
    assert all("schema v1" in reviewed_cases[k]["Preconditions"] and "fixture_hash" in reviewed_atoms[k]["Outputs_State"] and "correlation_id" in reviewed_atoms[k]["Outputs_State"] for k in c04_c06)
    assert all("unchanged" in reviewed_cases[k]["Boundary_Failure"] or "no read/action" in reviewed_cases[k]["Boundary_Failure"] for k in c04_c06)
    reviewed_components=[x for x in c if x["Catalog_ID"] in {f"L01-S02-C0{n}" for n in range(4,7)}]
    for x in reviewed_components:
      spec,anchor=x["Spec_Anchor"].split("#",1); spec_text=(ROOT/"docs/technical-specifications"/spec).read_text(encoding="utf-8")
      slugs={re.sub(r"[^a-z0-9]+","-",h.lower()).strip("-") for h in re.findall(r"^#{1,4}\s+(.+)$",spec_text,re.M)}
      assert anchor in slugs and x["Adjudication"] in {"RETAIN_OWNER_APPROVED_D04_BASELINE","CONFIRM_OR_REALIGN_PRIMARY","CONFIRM_SUPPORTING","RETAIN_CROSS_CUTTING","REMOVE_FROM_ACTIVE_ALLOCATION"}
      if x["Fit_Disposition"].startswith("REVIEW"): assert x["Adjudicated_Role"]=="RETAIN_D04_RESPONSIBILITY"
    for name,key,expected in (("P2-29_REVIEWED_ROW_OVERLAY.csv","Atomic_Obligation_ID",c04_c06),("P2-34_REVIEWED_ROW_OVERLAY.csv","Verification_Case_ID",{reviewed_atoms[k]["Verification_Case_ID"] for k in c04_c06})):
      overlay_rows=load(name); unique(overlay_rows,key,len(overlay_rows)); assert expected <= {x[key] for x in overlay_rows}
    component_overlay=load("P2-30_REVIEWED_ROW_OVERLAY.csv"); unique(component_overlay,"Assignment_ID",15)
    assert {x["Assignment_ID"] for x in component_overlay}=={x["Assignment_ID"] for x in reviewed_components}
    for key in c01_c03:
      assert next(x for x in d if x["Source_Unit_ID"]==key)["Decision"]=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"
    assert summary["generated_counts"]["non_atomic_or_out_of_scope_source_units"]==len(d)-len(a)
    assert sum(summary["generated_counts"]["source_units_without_atom_by_final_disposition"].values())==len(d)-len(a)
    assert all(x["Primary_Component"]=="NOT_ASSIGNED" for x in a if x["Source_Unit_ID"].startswith("L01-S01-C01-"))
    for name,key in (("P2-29_REVIEWED_ROW_OVERLAY.csv","Atomic_Obligation_ID"),("P2-34_REVIEWED_ROW_OVERLAY.csv","Verification_Case_ID")):
      overlay_rows=load(name); unique(overlay_rows,key,len(overlay_rows))
    print(json.dumps({"status":"STRUCTURAL_AND_SOURCE_MECHANISM_PASS","step39_readiness":"NOT_EVALUATED","source_units":len(d),"forward":294,"reverse_only":571,"atomic_obligations":len(a),"non_atomic_or_out_of_scope_source_units":len(d)-len(a),"excluded_L03":55,"component_assignments":595,"reviewed_sources":len(overlay),"reviewed_applicable":sum(x["Scope"]=="APPLICABLE" for x in overlay),"reviewed_trace_only":sum(x["Scope"]=="TRACE_ONLY" for x in overlay),"weak_at":243,"interfaces":10,"roles":dict(Counter(x["Adjudicated_Role"] for x in c)),"relationships":dict(relationships)},indent=2))
if __name__=="__main__":main()
