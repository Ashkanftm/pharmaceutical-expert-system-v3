"""Duplicate guarded Wave 15 source review authoring."""
import csv, json, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b
E=b.OUT
def load(n):
    with (E/n).open(encoding="utf-8", newline="") as f: return list(csv.DictReader(f))
def save(n, rows): b.write_csv(E/n, rows)
reverse,forward,components,topics=(b.read(x) for x in ("reverse","forward","components","at"))
dec=load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv"); ov=load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
ao=load("P2-29_REVIEWED_ROW_OVERLAY.csv"); co=load("P2-34_REVIEWED_ROW_OVERLAY.csv")
reviewed={x["Source_Unit_ID"] for x in ov if x.get("Decision")=="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION"}
wave15_ids={f"L01-S01-C05-O{n:02d}" for n in range(16,31)} | {f"L01-S01-C06-O{n:02d}" for n in range(1,6)}
overlap=wave15_ids & reviewed
assert not overlap or overlap==wave15_ids, f"partial prior Wave15 review; refusing: {sorted(overlap)}"
if overlap==wave15_ids:
    expected_applicable={*(f"L01-S01-C05-O{n:02d}" for n in (*range(16,26),27)),"L01-S01-C06-O05"}
    scopes={x["Source_Unit_ID"]:x["Scope"] for x in ov if x["Source_Unit_ID"] in wave15_ids}
    expected_trace={"L01-S01-C05-O26","L01-S01-C05-O28","L01-S01-C05-O29","L01-S01-C06-O02","L01-S01-C06-O03"}
    expected_na={"L01-S01-C05-O30","L01-S01-C06-O01","L01-S01-C06-O04"}
    assert {k for k,v in scopes.items() if v=="APPLICABLE"}==expected_applicable, scopes
    assert {k for k,v in scopes.items() if v=="TRACE_ONLY"}==expected_trace, scopes
    assert {k for k,v in scopes.items() if v=="NOT_APPLICABLE"}==expected_na
    disposition_by_id={x["Source_Unit_ID"]:x for x in dec}
    for sid in wave15_ids:
        row=disposition_by_id[sid]
        assert row["Scope"]==scopes[sid] and row["Disposition"]==("CONTEXT_RATIONALE" if sid in expected_trace else ("EXPLICIT_EXCLUSION" if sid in expected_na and sid!="L01-S01-C06-O01" else ("HEADING" if sid=="L01-S01-C06-O01" else "OBLIGATION")))
        assert row["Derived_Atomic_IDs"]==(sid if sid in expected_applicable else "")
    contracts=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv"); cases=load("P2-34_DESIGN_VERIFICATION_CASES.csv")
    atom_ids=[x["Atomic_Obligation_ID"] for x in contracts]; case_ids=[x["Atomic_Obligation_ID"] for x in cases]
    assert [x for x in atom_ids if x in wave15_ids]==sorted(expected_applicable)
    assert [x for x in case_ids if x in wave15_ids]==sorted(expected_applicable)
    assert not ((expected_trace|expected_na)&(set(atom_ids)|set(case_ids)))
    assert all(sum(x["Atomic_Obligation_ID"]==sid for x in contracts)==1 for sid in expected_applicable)
    assert all(sum(x["Atomic_Obligation_ID"]==sid for x in cases)==1 for sid in expected_applicable)
    assert all(x["Primary_Component"]=="NOT_ASSIGNED" and not x["Supporting_Components"] and x["Decision"]=="DESIGNED" and x["Acceptance"]=="NOT_RUNTIME_ACCEPTED" and "Step 30 not started" in x["Issue"] for x in contracts if x["Source_Unit_ID"] in expected_applicable), [(x["Source_Unit_ID"],x["Primary_Component"],x["Supporting_Components"],x["Decision"],x["Acceptance"],x["Issue"]) for x in contracts if x["Source_Unit_ID"] in expected_applicable]
    assert all(x["Execution_Status"]=="NOT_RUN" and x["Acceptance"]=="NOT_ACCEPTED" for x in cases if x["Atomic_Obligation_ID"] in expected_applicable)
    print(json.dumps({"mode":"verification_only","authoring":"refused","reviewed":20,"applicable":12,"trace_only":5,"not_applicable":3,"atoms":12,"contracts":12,"cases":12}))
    raise SystemExit(0)
batch=[(i+2,r) for i,r in enumerate(reverse) if r["Obligation_ID"] not in (reviewed-wave15_ids)][:20]
assert len(batch)==20, f"expected 20 uncovered reverse units, got {len(batch)}"
ids=[r["Obligation_ID"] for _,r in batch]
assert len(set(ids))==20 and not (set(ids)&(reviewed-wave15_ids))
assert set(ids)==wave15_ids, f"next uncovered batch differs from Wave15 source set: {ids}"
rb={r["Obligation_ID"]:(i+2,r) for i,r in enumerate(reverse)}; fids={r["Obligation_ID"] for r in forward}
cat=Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
with zipfile.ZipFile(cat) as z: root=ET.fromstring(z.read("word/document.xml"))
paras=["".join(t.text or "" for t in p.findall(".//w:t",ns)) for p in root.findall(".//w:body/w:p",ns)]
trace={"L01-S01-C05-O28","L01-S01-C05-O29","L01-S01-C06-O02","L01-S01-C06-O03"}
not_applicable={"L01-S01-C05-O30","L01-S01-C06-O01","L01-S01-C06-O04"}
reason={"L01-S01-C05-O28":"owner approval status is source authority metadata, not a system obligation","L01-S01-C05-O29":"frozen-content status records approval provenance, not runtime behavior","L01-S01-C05-O30":"substantive Catalog changes and version approval are owner-controlled external governance; excluded from system workflow by V3 boundary","L01-S01-C06-O01":"Exact Catalog paragraph 218 heading L01-S01-C06 — Project Scope and Boundaries; non-operative label, no obligation inferred.","L01-S01-C06-O02":"approved-and-frozen status describes owner decision provenance, not system behavior","L01-S01-C06-O03":"Exact Catalog fragment This version of C06 is frozen; is frozen-version provenance metadata, retained for traceability only, consistent with C05-O29 and C06-O02.","L01-S01-C06-O04":"Exact source fragment future changes require formal scope/change control: owner-handled change control excluded from product workflow."}
out={"L01-S01-C05-O16":"future capability is never emitted as current; only source-linked evidence-backed states appear in current status output","L01-S01-C05-O17":"status assignment includes reviewable evidence references and rejects design-only, code-presence-only, or agent-assertion-only inputs","L01-S01-C05-O18":"verified output states the tested conditions and limitations and makes no universal guarantee outside them","L01-S01-C05-O19":"insufficient evidence yields UNKNOWN or UNVERIFIED without promotion","L01-S01-C05-O20":"assumption-only input leaves the prior status unchanged and records no promotion","L01-S01-C05-O21":"implemented-but-unverified remains a distinct explicit status in output","L01-S01-C05-O22":"artifact presence alone does not produce correctness, execution, live-effect, acceptance, or readiness status","L01-S01-C05-O23":"scientific, execution, and security assessments are represented as separate evidence dimensions","L01-S01-C05-O24":"evidence typed for one dimension cannot satisfy another dimension without its own evaluation","L01-S01-C05-O25":"each status transition records evidence, evaluation, conditions, limitations, and decision references","L01-S01-C05-O27":"in-scope design/documentation obligation: define schema, evidence requirements, unresolved thresholds, and verification procedure anchors without creating external governance workflow","L01-S01-C06-O01":"scope classification reports in-scope, conditional, out-of-scope, or needs-review with source basis and boundary; safe adjacent education remains available","L01-S01-C06-O05":"scope output states responsibility and authority/access/execution/safety/legal/governance constraints while excluding external approval workflows"}
atoms=[]; cases=[]; new=[]; sa=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")[0]; sc=load("P2-34_DESIGN_VERIFICATION_CASES.csv")[0]
for sid in ids:
    d=next(x for x in dec if x["Source_Unit_ID"]==sid); rn,rr=rb[sid]; src=rr["Verbatim_Catalog_Obligation_Unit"].strip(); hits=[i for i,p in enumerate(paras) if src in p]; assert hits, sid
    pn=hits[0]+1; clause=rr["Catalog_ID"]; cr=sum(x["Catalog_ID"]==clause for x in components); tr=sum(x["Catalog_ID"]==clause for x in topics); scope="TRACE_ONLY" if sid in trace else ("NOT_APPLICABLE" if sid in not_applicable else "APPLICABLE")
    why=reason.get(sid,"Distinct success criterion, individually measurable using a synthetic educational fixture.")
    rn += 1
    span="Catalog v1.0 paragraph {}; D02 reverse row {}; forward {}; clause component rows {}; clause AT rows {}; clause evidence only".format(pn,rn,"same ID" if sid in fids else "reverse-only",cr,tr)
    oracle="{}: evaluate source text {!r}; return structured outcome, source ID, fixture hash, correlation ID, evidence, uncertainty, and limitations.".format(sid,src)
    rationale="Catalog v1.0 SHA-256 {}; exact text in paragraph {}: {} D02 reverse row {} exact; same-ID forward {}; clause component rows {}, AT rows {}; no unit assignments inferred, Step 30 separate. {}".format(b.CATALOG_HASH,pn,paras[hits[0]],rn,"present" if sid in fids else "absent; no duty inferred",cr,tr,why)
    if scope=="APPLICABLE": rationale+=" Oracle: {} Synthetic local educational fixture only; no patient data, clinical recommendation/validation, external governance workflow, or real execution.".format(oracle)
    d.update(Source_Span=span,Forward_ID=sid if sid in fids else "",Forward_Relationship="SAME_ID_FORWARD" if sid in fids else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED",D02_Status_Preserved=rr["Reverse_Coverage_Status"],Disposition="CONTEXT_RATIONALE" if scope=="TRACE_ONLY" else ("EXPLICIT_EXCLUSION" if scope=="NOT_APPLICABLE" else "OBLIGATION"),Scope=scope,Rationale=rationale,Derived_Atomic_IDs=sid if scope=="APPLICABLE" else "",Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION",Work="COMPLETED_FOR_STEP28_BATCH",Check="SOURCE_AND_D02_EVIDENCE_RECORDED",Maturity="DESIGN_EVIDENCE",Acceptance="NOT_ACCEPTED",Currency="CURRENT",Issue="Source review is not semantic acceptance; Step 30 separate")
    new.append({k:d.get(k,"") for k in ov[0]})
    if scope!="APPLICABLE": continue
    cid="P2-DV-"+sid; fixture="fixture_id={}; schema_version=1; synthetic_only=true; correlation_id={}".format(sid,sid.lower()); measured=out[sid]
    a=sa.copy(); a.update(Atomic_Obligation_ID=sid,Source_Unit_ID=sid,Catalog_ID=clause,Atomic_Text=src,Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC",Trigger="Evaluate synthetic fixture {}; zero external effects".format(sid),Inputs=fixture,Behavior_Rules=oracle+" Observable: "+measured+". Missing evidence returns NEEDS_REVIEW/BLOCKED; preserve state; no external effects.",Outputs_State="source_id={}; fixture_hash=SHA256(fixture); correlation_id={}; {}".format(sid,sid.lower(),measured),Primary_Component="NOT_ASSIGNED",Supporting_Components="",Specification_Anchor="TS-V3-CROSS-CUTTING-FOUNDATION.md#scope",Verification_Case_ID=cid,Decision="DESIGNED",Work="SPECIFIED",Check="SOURCE_AND_DESIGN_ORACLE_RECORDED",Maturity="IMPLEMENTATION_READY_DESIGN",Acceptance="NOT_RUNTIME_ACCEPTED",Currency="CURRENT",Issue="Wave15 source clauses lack row-level component/AT assignments; any candidate mapping is not a Step 30 adjudication; Step 30 not started")
    c=sc.copy(); c.update(Verification_Case_ID=cid,Atomic_Obligation_ID=sid,Catalog_ID=clause,Purpose="Measure source-specific capability-status criterion {}".format(sid),Preconditions="Schema v1 deterministic synthetic local educational fixture; no implementation presumed",Inputs=fixture,Expected_Observable_Result=oracle+" Observable: "+measured,Boundary_Failure="{}: missing evidence returns NEEDS_REVIEW/BLOCKED with reason; preserve pre-state hash; zero external/protected actions".format(sid),Evidence_Artifact="future evidence/phase3/{}/result.json with source, fixture, spec/build hashes".format(cid),Pass_Criteria="Assert source ID, fixture hash, correlation ID, individualized result ({}), evidence and boundary behavior; NOT_RUN until executed".format(measured),Acceptance_Authority="A-17 records verification; owner or delegated release authority accepts at applicable future gate",Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST",Execution_Status="NOT_RUN",Acceptance="NOT_ACCEPTED")
    atoms.append(a); cases.append(c)
assert len(new)==20 and len(atoms)==12 and len(cases)==12
assert {x["Source_Unit_ID"] for x in new if x["Scope"]=="APPLICABLE"}==({f"L01-S01-C05-O{n:02d}" for n in (*range(16,26),27)}|{"L01-S01-C06-O05"})
assert {x["Source_Unit_ID"] for x in new if x["Scope"]=="TRACE_ONLY"}==trace
assert {x["Source_Unit_ID"] for x in new if x["Scope"]=="NOT_APPLICABLE"}==not_applicable
applicable_ids={x["Source_Unit_ID"] for x in new if x["Scope"]=="APPLICABLE"}
assert not (trace|not_applicable)&{x["Atomic_Obligation_ID"] for x in ao}
assert not (trace|not_applicable)&{x["Atomic_Obligation_ID"] for x in co}
by={x["Source_Unit_ID"]:x for x in new}; dec=[by.get(x["Source_Unit_ID"],x) for x in dec]; ov=[x for x in ov if x["Source_Unit_ID"] not in ids]+new; ao=[x for x in ao if x["Source_Unit_ID"] not in ids]+atoms; co=[x for x in co if x["Atomic_Obligation_ID"] not in ids]+cases
save("P2-28_SOURCE_UNIT_DISPOSITIONS.csv",dec); save("P2-28_REVIEWED_DECISION_OVERLAY.csv",ov); save("P2-29_REVIEWED_ROW_OVERLAY.csv",ao); save("P2-34_REVIEWED_ROW_OVERLAY.csv",co)
print(json.dumps({"reviewed":20,"applicable":sum(x["Scope"]=="APPLICABLE" for x in new),"trace_only":sum(x["Scope"]=="TRACE_ONLY" for x in new),"not_applicable":sum(x["Scope"]=="NOT_APPLICABLE" for x in new),"atoms":len(atoms),"contracts":len(atoms),"cases":len(cases),"first":ids[0],"last":ids[-1],"first_reverse_row":batch[0][0]+1,"last_reverse_row":batch[-1][0]+1},ensure_ascii=False))


