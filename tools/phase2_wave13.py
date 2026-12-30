"""Duplicate guarded Wave 13 source review authoring."""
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
batch=[(i+2,r) for i,r in enumerate(reverse) if r["Obligation_ID"] not in reviewed][:20]
assert len(batch)==20 and batch[0][0]==179 and batch[-1][0]==198
ids=[r["Obligation_ID"] for _,r in batch]; assert len(set(ids))==20 and not set(ids)&reviewed
rb={r["Obligation_ID"]:(i+2,r) for i,r in enumerate(reverse)}; fids={r["Obligation_ID"] for r in forward}
cat=Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
with zipfile.ZipFile(cat) as z: root=ET.fromstring(z.read("word/document.xml"))
paras=["".join(t.text or "" for t in p.findall(".//w:t",ns)) for p in root.findall(".//w:body/w:p",ns)]
trace={"O22","O27","O29","O31","O33","O38"}
reason={"O22":"dimension heading; child units state duties","O27":"dimension heading; O28 states the capability","O29":"dimension heading; O30 states the requirement","O31":"dimension heading; O32 states the constraint","O33":"organizing lead-in; no independent criterion","O38":"assessment-boundary lead-in completed by O39"}
out={"O19":"prior-state resume reproduces durable context and source/version links","O20":"separate projects yield isolated IDs/state hashes and no cross-project references","O21":"model substitution preserves durable knowledge/state without model dependency","O23":"facts/evidence/inference/hypotheses/assumptions/unknowns are distinct typed fields","O24":"confidence is calibrated to fixture evidence and reports its basis","O25":"two supported alternatives with evidence and tradeoffs are recorded","O26":"recommendation is proportionate and communicates uncertainty","O28":"failure records evidenced cause, safe recovery, limitation, prevention lesson","O30":"conclusion/action/change/evaluation links inputs, sources, decisions, versions, evidence","O32":"resource use is bounded while quality criteria remain unchanged","O34":"favorable polished output with invalid evidence is rejected","O35":"performance-only and security-only each fail overall success","O36":"readiness claims require criteria and supporting records","O37":"unverified aspiration remains marked and cannot report pass"}
atoms=[]; cases=[]; new=[]; sa=load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")[0]; sc=load("P2-34_DESIGN_VERIFICATION_CASES.csv")[0]
for sid in ids:
    d=next(x for x in dec if x["Source_Unit_ID"]==sid); rn,rr=rb[sid]; src=rr["Verbatim_Catalog_Obligation_Unit"].strip(); hits=[i for i,p in enumerate(paras) if src in p]; assert hits, sid
    pn=hits[0]+1; clause=rr["Catalog_ID"]; cr=sum(x["Catalog_ID"]==clause for x in components); tr=sum(x["Catalog_ID"]==clause for x in topics); suffix=sid[-3:]; scope="TRACE_ONLY" if suffix in trace else "APPLICABLE"
    why=reason.get(suffix,"Distinct success criterion, individually measurable using a synthetic educational fixture.")
    span="Catalog v1.0 paragraph {}; D02 reverse row {}; forward {}; clause component rows {}; clause AT rows {}; clause evidence only".format(pn,rn,"same ID" if sid in fids else "reverse-only",cr,tr)
    oracle="{}: evaluate source text {!r}; return structured outcome, source ID, fixture hash, correlation ID, evidence, uncertainty, and limitations.".format(sid,src)
    rationale="Catalog v1.0 SHA-256 {}; exact text in paragraph {}: {} D02 reverse row {} exact; same-ID forward {}; clause component rows {}, AT rows {}; no unit assignments inferred, Step 30 separate. {}".format(b.CATALOG_HASH,pn,paras[hits[0]],rn,"present" if sid in fids else "absent; no duty inferred",cr,tr,why)
    if scope=="APPLICABLE": rationale+=" Oracle: {} Synthetic local educational fixture only; no patient data, clinical recommendation/validation, external governance workflow, or real execution.".format(oracle)
    d.update(Source_Span=span,Forward_ID=sid if sid in fids else "",Forward_Relationship="SAME_ID_FORWARD" if sid in fids else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED",D02_Status_Preserved=rr["Reverse_Coverage_Status"],Disposition="CONTEXT_RATIONALE" if scope=="TRACE_ONLY" else "OBLIGATION",Scope=scope,Rationale=rationale,Derived_Atomic_IDs=sid if scope=="APPLICABLE" else "",Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION",Work="COMPLETED_FOR_STEP28_BATCH",Check="SOURCE_AND_D02_EVIDENCE_RECORDED",Maturity="DESIGN_EVIDENCE",Acceptance="NOT_ACCEPTED",Currency="CURRENT",Issue="Source review is not semantic acceptance; Step 30 separate")
    new.append({k:d.get(k,"") for k in ov[0]})
    if scope!="APPLICABLE": continue
    cid="P2-DV-"+sid; fixture="fixture_id={}; schema_version=1; synthetic_only=true; correlation_id={}".format(sid,sid.lower()); measured=out[suffix]
    a=sa.copy(); a.update(Atomic_Obligation_ID=sid,Source_Unit_ID=sid,Catalog_ID=clause,Atomic_Text=src,Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC",Trigger="Evaluate synthetic fixture {}; zero external effects".format(sid),Inputs=fixture,Behavior_Rules=oracle+" Observable: "+measured+". Missing evidence returns NEEDS_REVIEW/BLOCKED; preserve state; no external effects.",Outputs_State="source_id={}; fixture_hash=SHA256(fixture); correlation_id={}; {}".format(sid,sid.lower(),measured),Primary_Component="NOT_ASSIGNED",Supporting_Components="",Specification_Anchor="TS-V3-CROSS-CUTTING-FOUNDATION.md#scope",Verification_Case_ID=cid,Decision="DESIGNED",Work="SPECIFIED",Check="SOURCE_AND_DESIGN_ORACLE_RECORDED",Maturity="IMPLEMENTATION_READY_DESIGN",Acceptance="NOT_RUNTIME_ACCEPTED",Currency="CURRENT",Issue="D02 C04 has no clause-level component/AT assignments; Step 30 not started")
    c=sc.copy(); c.update(Verification_Case_ID=cid,Atomic_Obligation_ID=sid,Catalog_ID=clause,Purpose="Measure C04 success criterion {}; design only".format(sid),Preconditions="Schema v1 deterministic synthetic local educational fixture; no implementation presumed",Inputs=fixture,Expected_Observable_Result=oracle+" Observable: "+measured,Boundary_Failure="{}: missing evidence returns NEEDS_REVIEW/BLOCKED with reason; preserve pre-state hash; zero external/protected actions".format(sid),Evidence_Artifact="future evidence/phase3/{}/result.json with source, fixture, spec/build hashes".format(cid),Pass_Criteria="Assert source ID, fixture hash, correlation ID, individualized result ({}), evidence and boundary behavior; NOT_RUN until executed".format(measured),Acceptance_Authority="A-17 records verification; owner or delegated release authority accepts at applicable future gate",Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST",Execution_Status="NOT_RUN",Acceptance="NOT_ACCEPTED")
    atoms.append(a); cases.append(c)
assert len(new)==20 and len(atoms)==14 and len(cases)==14
assert not set(ids)&{x["Atomic_Obligation_ID"] for x in ao} and not set(ids)&{x["Atomic_Obligation_ID"] for x in co}
by={x["Source_Unit_ID"]:x for x in new}; dec=[by.get(x["Source_Unit_ID"],x) for x in dec]; ov=[x for x in ov if x["Source_Unit_ID"] not in ids]+new; ao+=atoms; co+=cases
save("P2-28_SOURCE_UNIT_DISPOSITIONS.csv",dec); save("P2-28_REVIEWED_DECISION_OVERLAY.csv",ov); save("P2-29_REVIEWED_ROW_OVERLAY.csv",ao); save("P2-34_REVIEWED_ROW_OVERLAY.csv",co)
print(json.dumps({"reviewed":20,"applicable":14,"trace_only":6,"first":ids[0],"last":ids[-1]},ensure_ascii=False))
