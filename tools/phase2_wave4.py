"""Record Catalog-order Wave 4 source and dependent row decisions."""
import csv, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b
E=b.OUT
def load(n):
    with (E/n).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
def save(n,r):
    if r: b.write_csv(E/n,r)
    elif n=="P2-35_REVIEWED_ROW_OVERLAY.csv":
        with (E/n).open(encoding="utf-8",newline="") as f: fields=next(csv.reader(f))
        b.write_csv(E/n,[],fields)
reverse=b.read("reverse"); forward=b.read("forward"); components=b.read("components"); topics=b.read("at")
source=load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv"); source_overlay=load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
atom_overlay=load("P2-29_REVIEWED_ROW_OVERLAY.csv"); case_overlay=load("P2-34_REVIEWED_ROW_OVERLAY.csv")
component_overlay=load("P2-30_REVIEWED_ROW_OVERLAY.csv"); at_overlay=load("P2-35_REVIEWED_ROW_OVERLAY.csv")
atoms={r["Atomic_Obligation_ID"]:r for r in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
cases={r["Atomic_Obligation_ID"]:r for r in load("P2-34_DESIGN_VERIFICATION_CASES.csv")}
source_by={r["Source_Unit_ID"]:r for r in source}; reverse_by={r["Obligation_ID"]:(n+2,r) for n,r in enumerate(reverse)}
forward_by={r["Obligation_ID"]:r for r in forward}
ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
cat=Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
with zipfile.ZipFile(cat) as z: root=ET.fromstring(z.read("word/document.xml"))
paragraphs=["".join(t.text or "" for t in p.findall(".//w:t",ns)) for p in root.findall(".//w:body/w:p",ns)]
hi=next(i for i,p in enumerate(paragraphs) if p.startswith("L01-S01-C01 ")); context=" ".join(paragraphs[hi+1:hi+4])
meanings={
"L01-S01-C01-O02":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic profile-101: emit identity_scope=pharmaceutical-plus-related-interdisciplinary, status=INTENDED_SCOPE, competence_claim=NOT_ESTABLISHED; list declared domain axes without claiming capability coverage."),
"L01-S01-C01-O03":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic q-103 spans six lifecycle stages: return declared domains in Catalog order, coverage_status=INTENDED_SCOPE, implemented_coverage=UNVERIFIED, and exact missing domains."),
"L01-S01-C01-O04":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic q-104 names statistics, engineering, equipment design: return each as supporting discipline, relevance=CONTEXTUAL, coverage_status=INTENDED_SCOPE; no capability claim absent evidence."),
"L01-S01-C01-O05":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic q-105 requires evidence comparison and teaching: return response_modes=[retrieval,reasoning,critique,teaching], retrieval_only=false, capability_status=DESIGN_INTENT_ONLY; retrieval-only candidate fails."),
"L01-S01-C01-O06":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic learning task with premise A/counterexample B: return distinct nonempty explanation, reasoning_steps_summary, critique_of_A, alternative_B, development_next_step; label educational, non-clinical."),
"L01-S01-C01-O07":("OBLIGATION","APPLICABLE","Synthetic project P-107 spans formulation, analysis, quality: return workstreams and dependencies formulation->analysis->quality plus rationale; coordination=DESIGN_ONLY; no executed-task claim."),
"L01-S01-C01-O08":("IDENTITY_PRINCIPLE","APPLICABLE","Synthetic dashboard over six domains with two evidence-backed records: target=COMPREHENSIVE_CONTINUOUS_IMPROVEMENT, demonstrated_domains=2, unsubstantiated_domains=4, competence_complete=false, aspiration_status=LONG_TERM_OBJECTIVE."),
"L01-S01-C01-O09":("OBLIGATION","APPLICABLE","Synthetic DEV-109 has plan/evaluation design but no runtime results: aspiration=true, development_evidence_refs=[plan,evaluation-design], continuous_improvement_status=PLANNED, current_competence_proven=false."),
"L01-S01-C01-O10":("RESTRICTION_EXCEPTION","APPLICABLE","Fixture claim 'complete expertise' lacks coverage evidence: claim_status=PROHIBITED_UNSUPPORTED, evidence_status=INSUFFICIENT, user_visible_limitation=true; reject complete/infallible/universally-sufficient wording.")}
ids=[f"L01-S01-C01-O{n:02d}" for n in range(1,12)]
for sid in ids:
    row=source_by[sid]; ri,rev=reverse_by[sid]; cid=row["Catalog_ID"]
    assert cid=="L01-S01-C01" and rev["Catalog_ID"]==cid and bool(rev["Verbatim_Catalog_Obligation_Unit"]) and any(x["Catalog_ID"]=="L01-S02-C01" for x in components)
    fwd="same-ID forward present" if sid in forward_by else "reverse-only; no forward duty inferred"
    basis=f"Catalog v1.0 SHA-256 87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b; clause heading body paragraph {hi+1}, clause text paragraphs {hi+2}–{hi+4} (1-based); exact source text is retained in D02 reverse row {ri}, {fwd}; clause component register {cid}. Exact source unit: {row['Source_Text']}"
    if sid in {ids[0],ids[10]}:
        disp,scope,derived=("HEADING" if sid==ids[0] else "CONTEXT_RATIONALE"),"TRACE_ONLY",""; rationale=basis+(" Clause label is trace context only; no proposition or independent atom/case." if sid==ids[0] else " Subheading names the intellectual-autonomy subsection; its operative duties follow in O12 onward, so the label creates no independent atom/case.")
    else:
        disp,scope,oracle=meanings[sid]; derived=sid
        rationale=basis+" Context: "+context+" Decision: "+oracle+" Intended identity does not prove current implementation. Synthetic local educational data only; no patient data, clinical recommendation/validation, or external governance workflow."
    row.update(Source_Span=f"Catalog v1.0 body paragraph {hi+3}; D02 reverse row {ri}; forward {fwd}; component register {cid}",Disposition=disp,Scope=scope,Rationale=rationale,Derived_Atomic_IDs=derived,Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION",Work="COMPLETED_FOR_STEP28_BATCH",Check="SOURCE_AND_D02_EVIDENCE_RECORDED",Maturity="DESIGN_EVIDENCE",Acceptance="NOT_ACCEPTED",Currency="CURRENT",Issue="NONE")
    source_overlay=[x for x in source_overlay if x["Source_Unit_ID"]!=sid]+[{k:row.get(k,"") for k in source_overlay[0]}]
    if scope!="APPLICABLE": continue
    atom=atoms[sid].copy(); case=cases[sid].copy(); primary,support=b.primary_for(forward_by.get(sid,rev)); oracle=meanings[sid][2]
    corr="w4-"+sid[-5:]; case_id="P2-DV-"+sid
    fixture=f"fixture_id={sid}; schema_version=1; synthetic_only=true; {oracle}; correlation_id={corr}"
    atom.update(Atomic_Obligation_ID=sid,Source_Unit_ID=sid,Catalog_ID=cid,Atomic_Text=row["Source_Text"],Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC",Trigger=f"Synthetic educational fixture evaluates {sid}; no external effects",Inputs=fixture,Behavior_Rules=oracle,Outputs_State=f"schema_version=1; source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; exact typed result fields; state unchanged on invalid branch",Primary_Component=primary,Supporting_Components=";".join(support),Specification_Anchor=b.SPEC[primary],Verification_Case_ID=case_id,Decision="DESIGNED",Work="SPECIFIED",Check="SOURCE_AND_DESIGN_ORACLE_RECORDED",Maturity="IMPLEMENTATION_READY_DESIGN",Acceptance="NOT_RUNTIME_ACCEPTED",Currency="CURRENT",Issue="NONE")
    case.update(Verification_Case_ID=case_id,Atomic_Obligation_ID=sid,Catalog_ID=cid,Purpose=f"Measure source-specific identity/principle oracle for {sid}; does not assert runtime capability",Preconditions="schema v1; deterministic synthetic fixture; isolated local educational mode; no patient data; identified build required for execution",Inputs=fixture,Expected_Observable_Result=f"source_id={sid}; schema_version=1; fixture_hash=SHA256(fixture); correlation_id={corr}; {oracle}",Boundary_Failure=f"Remove required fixture field or inject unsupported completeness claim: return NEEDS_REVIEW or PROHIBITED_UNSUPPORTED; identify reason; preserve state hash sha256:before; zero external/protected actions.",Evidence_Artifact=f"evidence/phase3/{case_id}/result.json plus fixture.json, fixture SHA-256, source/build IDs and state diff",Pass_Criteria=f"Assert exact source ID, schema, fixture hash, correlation and every field/value in oracle: {oracle}; boundary explicit and state unchanged. NOT_RUN until executed.",Acceptance_Authority="A-17 records future verification; owner or delegated release authority accepts at applicable future gate.",Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST",Execution_Status="NOT_RUN",Acceptance="NOT_ACCEPTED")
    atom_overlay=[x for x in atom_overlay if x["Atomic_Obligation_ID"]!=sid]+[atom]
    case_overlay=[x for x in case_overlay if x["Verification_Case_ID"]!=case_id]+[case]

# Clause-specific role decisions; D04 current responsibilities remain intact.
for row in load("P2-30_COMPONENT_ASSIGNMENT_ADJUDICATIONS.csv"):
    if row["Catalog_ID"]!="L01-S01-C01": continue
    rel=row["Role_Relationship"]; fit=row["Fit_Disposition"]; comp=row["Component_ID"]
    if fit.startswith("REVIEW") or "POTENTIAL_PRIMARY" in rel: allocation="RETAIN_OWNER_APPROVED_D04_BASELINE"; role="RETAIN_D04_RESPONSIBILITY"; action="retain review-required responsibility; no transfer"
    elif "RECOMMENDED_PRIMARY" in rel: allocation="CONFIRM_OR_REALIGN_PRIMARY"; role="PRIMARY"; action="retain primary realization responsibility"
    elif "RECOMMENDED_SUPPORTING" in rel: allocation="CONFIRM_SUPPORTING"; role="SUPPORTING"; action="supporting realization; D04 responsibility remains assigned"
    else: allocation="RETAIN_CROSS_CUTTING"; role="RETAIN_D04_RESPONSIBILITY"; action="retain D04 responsibility as cross-cutting identity concern"
    row.update(Adjudicated_Role=role,Adjudication=allocation,Rationale=f"{row['Assignment_ID']} {comp}: C01 defines system identity, intended domain and cross-cutting principles. D02 relationship={rel}; fit={fit}; D04 responsibility={row['D04_Responsibility']}. Decision: {action}. Preserve D04 role, name and responsibility; no transfer. {row['Spec_Anchor']} is a design reference, not acceptance. V3 remains local synthetic educational, non-clinical.",Decision="DELEGATED_TECHNICAL_DISPOSITION",Work="COMPLETED_FOR_WAVE4",Check="CLAUSE_SPECIFIC_ROLE_REVIEW_RECORDED",Acceptance="NOT_ACCEPTED")
    component_overlay=[x for x in component_overlay if x["Assignment_ID"]!=row["Assignment_ID"]]+[row]

# AT topic links remain non-normative; original decision/status fields are unchanged.
generated_at=load("P2-35_AT_REFERENCE_DISPOSITIONS.csv")
for i,topic in enumerate(topics,1):
    if topic["Catalog_ID"]!="L01-S01-C01": continue
    ref=f"P2-AT-{i:03d}"; row=next(x.copy() for x in generated_at if x["AT_Reference_ID"]==ref)
    row.update(Phase2_Decision="WEAK_TOPIC_ONLY" if topic["Semantic_Screen_Result"].startswith("WEAK") else "RETAIN_CONTEXT_ONLY",Phase2_Work="COMPLETED_FOR_WAVE4",Phase2_Check="CATALOG_ORDER_CLAUSE_LINK_REVIEWED",Acceptance="NOT_ACCEPTED",Rationale=f"AT topic {topic['AT_ID']} '{topic['AT_Title']}' linked to C01 is architecture context, not a normative Catalog obligation. Screen={topic['Semantic_Screen_Result']}; prior D02 decision/work/check preserved. This wave credits no requirement coverage to AT presence; retain only as non-normative context.")
    at_overlay=[x for x in at_overlay if x["AT_Reference_ID"]!=ref]+[row]
save("P2-28_REVIEWED_DECISION_OVERLAY.csv",source_overlay); save("P2-29_REVIEWED_ROW_OVERLAY.csv",atom_overlay)
save("P2-30_REVIEWED_ROW_OVERLAY.csv",component_overlay); save("P2-34_REVIEWED_ROW_OVERLAY.csv",case_overlay)
save("P2-35_REVIEWED_ROW_OVERLAY.csv",at_overlay)
print("reviewed",ids)
