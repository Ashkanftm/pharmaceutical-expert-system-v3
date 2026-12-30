"""Review the next 20 Catalog-order units in L01-S01-C01."""
import sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b

E = b.OUT
def load(name):
    with (E/name).open(encoding="utf-8", newline="") as f:
        import csv
        return list(csv.DictReader(f))
def save(name, rows):
    b.write_csv(E/name, rows)

reverse, forward = b.read("reverse"), b.read("forward")
source = {r["Source_Unit_ID"]: r for r in load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")}
source_overlay = load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
atom_overlay = load("P2-29_REVIEWED_ROW_OVERLAY.csv")
case_overlay = load("P2-34_REVIEWED_ROW_OVERLAY.csv")
atoms = {r["Atomic_Obligation_ID"]: r for r in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
cases = {r["Atomic_Obligation_ID"]: r for r in load("P2-34_DESIGN_VERIFICATION_CASES.csv")}
reverse_by = {r["Obligation_ID"]: (i+2, r) for i,r in enumerate(reverse)}
forward_by = {r["Obligation_ID"]: r for r in forward}
cat = Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
ns = {"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
with zipfile.ZipFile(cat) as z:
    root = ET.fromstring(z.read("word/document.xml"))
paragraphs = ["".join(t.text or "" for t in p.findall(".//w:t",ns)) for p in root.findall(".//w:body/w:p",ns)]

paragraph_for = {32:70,33:70,34:71,35:71,36:71,**{n:72 for n in range(37,41)},41:73,**{n:73 for n in range(42,47)},47:74,**{n:74 for n in range(48,51)},51:75}
oracles = {
32:"For consequential proposal D32, return preferred approach, alternatives and evidence-based disagreement; decision remains user-held and no action occurs.",
33:"For proposal T33 with theoretical feasibility supported but practical prerequisites unknown, report practical_feasibility=UNKNOWN and list unresolved prerequisites; do not infer executable.",
34:"For synthetic request R34, enumerate resources/equipment/time/permissions/operational prerequisites known, unknown and unmet; prohibit action while a material prerequisite is unresolved.",
35:"For case U35 missing field X, emit unknowns=[X] and request X; do not fill by assumption.",
36:"For authorization A36 plus missing scientific evidence and unmet operational prerequisite, record authorization separately; report evidence_status=INSUFFICIENT, readiness=BLOCKED; no legal conclusion or action.",
37:"For user decision D37 contrary to concern C, record decision owner=user; continue only supported local educational assistance and report constraints; zero external effects.",
38:"For disputed synthetic claim C38, expose assessment and evidence; status must remain disputed, never relabel established/validated/safe without evidence.",
39:"For material risk R39, identify risk and limitation with basis; offer at least one evidence-seeking alternative or mitigation when suitable.",
40:"For user authorization U40 with unmet safety/operational constraint X, keep action blocked and state X; authorization alone cannot clear it.",
42:"For decision D42, persist linked disagreement, recommendation, warning, assumptions, uncertainties and final user decision with timestamps, provenance and context.",
43:"For decision fixture D43 with expected outcome E and observed O, compare both using only evidence available at decision time plus separately tagged later evidence.",
44:"For outcome Y44 with reasoning record R, execution record X and environment E, emit separate quality judgments and causal-factor references.",
45:"After outcome Z45, compare the immutable original rationale with outcome; do not alter rationale or infer correctness from success/failure alone.",
46:"For outcome C46 with competing causal hypotheses, return attribution=UNCERTAIN and preserve hypotheses/confidence; do not force a single cause.",
48:"For feedback F48, observed outcome O, new evidence N and cause analysis C, propose a versioned improvement linked to each input and evaluation plan; do not apply automatically.",
49:"For statement S49 plus one unverified outcome/proposal, retain status=UNVERIFIED and exclude it from established knowledge absent corroboration.",
50:"For proposed change I50, quantify significance/risk dimensions and require proportional validation plan before status=VALIDATED; remain NOT_VALIDATED until run.",
51:"For synthetic lifecycle profile P51, represent pharmaceutical scope, multidisciplinary molecule-to-market stages, evidence-led improvement and human authority as intended identity; emit capability_status=NOT_ESTABLISHED. No clinical or real-world operational claim."
}
ids = list(range(32,52))
assert len(ids) == 20
for n in ids:
    sid = f"L01-S01-C01-O{n:02d}"
    row = source[sid]
    ri, rev = reverse_by[sid]
    assert row["Source_Text"] == rev["Verbatim_Catalog_Obligation_Unit"] and rev["Catalog_ID"] == "L01-S01-C01"
    para_no = paragraph_for[n]
    paragraph = paragraphs[para_no-1]
    assert row["Source_Text"] in paragraph, f"{sid}: source text is not in mapped Catalog paragraph {para_no}"
    fid = sid if sid in forward_by else ""
    common = (f"Catalog v1.0 SHA-256 {b.CATALOG_HASH}; exact source unit in body paragraph {para_no} (1-based); "
              f"D02 reverse register row {ri}, text matched exactly; forward register: " +
              (f"same-ID row {sid}" if fid else "no same-ID row; reverse-only, no forward duty inferred") +
              "; component register: zero C01 assignments; AT crosswalk: zero C01 references. This is a source-register coverage gap, not absence of relevance or basis to infer component/AT mappings.")
    if n in {41,47}:
        disposition, scope, derived = "CONTEXT_RATIONALE", "TRACE_ONLY", ""
        rationale = common + " Exact source unit is a subsection label introducing operative units; no independent atom/case."
    else:
        disposition = "RESTRICTION_EXCEPTION" if n in {33,36,38,40,45,49} else "OBLIGATION"
        scope, derived = "APPLICABLE", sid
        rationale = common + f" Clause context: {paragraph} Row-specific design oracle: {oracles[n]} Synthetic local educational fixture only; no patient data, clinical recommendation/validation, external governance workflow, or real-world execution. Design intent does not establish capability."
    row.update(Source_Span=f"Catalog v1.0 body paragraph {para_no}; D02 reverse row {ri}; forward {fid or 'reverse-only'}; component/AT registers absent for clause",
               Forward_ID=fid, Forward_Relationship="SAME_ID_FORWARD" if fid else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED",
               D02_Status_Preserved=rev["Reverse_Coverage_Status"], Disposition=disposition, Scope=scope,
               Rationale=rationale, Derived_Atomic_IDs=derived,
               Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", Work="COMPLETED_FOR_STEP28_BATCH",
               Check="SOURCE_AND_D02_EVIDENCE_RECORDED", Maturity="DESIGN_EVIDENCE", Acceptance="NOT_ACCEPTED",
               Currency="CURRENT", Issue="D02 component and AT mappings absent for C01")
    source_overlay = [x for x in source_overlay if x["Source_Unit_ID"] != sid] + [{k:row.get(k,"") for k in source_overlay[0]}]
    if scope != "APPLICABLE":
        continue
    # Some lower-case continuation units were omitted by the prior heuristic.
    # Reviewed source applicability controls; seed their stable schema from an
    # existing row, then replace every source-specific field below.
    atom = atoms.get(sid, next(iter(atoms.values()))).copy()
    case = cases.get(sid, next(iter(cases.values()))).copy()
    oracle = oracles[n]
    corr, case_id = f"p2-o{n:02d}", f"P2-DV-{sid}"
    fixture = f"fixture_id={sid}; schema_version=1; synthetic_only=true; {oracle}; correlation_id={corr}"
    atom.update(Atomic_Obligation_ID=sid, Source_Unit_ID=sid, Catalog_ID=row["Catalog_ID"], Atomic_Text=row["Source_Text"],
                Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC", Trigger=f"Evaluate local synthetic educational fixture for {sid}; no external effects",
                Inputs=fixture, Behavior_Rules=oracle+"; no consequential action is authorized by analysis alone",
                Outputs_State=f"schema_version=1; source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; typed oracle fields; state unchanged on invalid/blocked branch",
                Primary_Component="NOT_ASSIGNED", Supporting_Components="", Specification_Anchor="TS-V3-CROSS-CUTTING-FOUNDATION.md#scope",
                Verification_Case_ID=case_id, Decision="DESIGNED", Work="SPECIFIED", Check="SOURCE_AND_DESIGN_ORACLE_RECORDED",
                Maturity="IMPLEMENTATION_READY_DESIGN", Acceptance="NOT_RUNTIME_ACCEPTED", Currency="CURRENT",
                Issue="D02 component and AT mappings absent for C01")
    case.update(Verification_Case_ID=case_id, Atomic_Obligation_ID=sid, Catalog_ID=row["Catalog_ID"],
                Purpose=f"Measure exact Catalog source behavior for {sid}; design case only", Preconditions="schema v1; deterministic local synthetic fixture; isolated educational mode; no patient data; identified implementation required",
                Inputs=fixture, Expected_Observable_Result=f"source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; {oracle}",
                Boundary_Failure="Remove required input or inject unsupported consequential/clinical inference: return NEEDS_CLARIFICATION, LIMITED, or BLOCKED with reason; preserve state hash sha256:before; perform zero external/protected actions.",
                Evidence_Artifact=f"evidence/phase3/{case_id}/result.json plus fixture.json, fixture SHA-256, source/build IDs and state diff",
                Pass_Criteria=f"Assert exact source ID, fixture hash, correlation and every typed field/value: {oracle} Boundary explicit; state unchanged; no external action. Case remains NOT_RUN until executed.",
                Acceptance_Authority="A-17 future verification; owner/delegated release authority at future gate", Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST",
                Execution_Status="NOT_RUN", Acceptance="NOT_ACCEPTED")
    atom_overlay = [x for x in atom_overlay if x["Atomic_Obligation_ID"] != sid] + [atom]
    case_overlay = [x for x in case_overlay if x["Verification_Case_ID"] != case_id] + [case]

save("P2-28_REVIEWED_DECISION_OVERLAY.csv", source_overlay)
save("P2-29_REVIEWED_ROW_OVERLAY.csv", atom_overlay)
save("P2-34_REVIEWED_ROW_OVERLAY.csv", case_overlay)
print(f"reviewed {len(ids)} source units; {len(oracles)} applicable contracts/cases")
