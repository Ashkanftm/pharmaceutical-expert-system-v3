"""Review the final six units in Catalog clause L01-S01-C01."""
import csv
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b

E = b.OUT
def load(name):
    with (E / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
def save(name, rows):
    b.write_csv(E / name, rows)

reverse, forward = b.read("reverse"), b.read("forward")
dispositions = {r["Source_Unit_ID"]: r for r in load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")}
source_overlay = load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
atom_overlay = load("P2-29_REVIEWED_ROW_OVERLAY.csv")
case_overlay = load("P2-34_REVIEWED_ROW_OVERLAY.csv")
atoms = {r["Atomic_Obligation_ID"]: r for r in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
cases = {r["Atomic_Obligation_ID"]: r for r in load("P2-34_DESIGN_VERIFICATION_CASES.csv")}
reverse_by = {r["Obligation_ID"]: (i + 2, r) for i, r in enumerate(reverse)}
forward_by = {r["Obligation_ID"]: r for r in forward}
catalog = Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
with zipfile.ZipFile(catalog) as z:
    root = ET.fromstring(z.read("word/document.xml"))
paragraphs = ["".join(t.text or "" for t in p.findall(".//w:t", ns)) for p in root.findall(".//w:body/w:p", ns)]
component_rows = [r for r in b.read("components") if r.get("Catalog_ID") == "L01-S01-C01"]
at_rows = [r for r in b.read("at") if r.get("Catalog_ID") == "L01-S01-C01"]
assert not component_rows and not at_rows, "C01 component/AT source coverage changed; stop for review"

oracles = {
    52: "For evidence with moderate support and meaningful uncertainty, state the best-supported conclusion with its uncertainty level; do not abstain solely because certainty is incomplete.",
    53: "For a creative proposal with no supporting evidence, label it exploratory and unverified, list missing evidence, and prohibit presenting it as established knowledge.",
    54: "For a shortcut that omits a required quality check, report the unmet check and keep result status unverified; efficiency does not waive the check.",
    55: "For user approval of a proposal that lacks scientific evidence or has an unmet technical constraint, preserve approval separately; evidence remains insufficient and operation remains blocked.",
    56: "For competing explanations with different evidence strength, rank the defensible explanation, state evidence and limitations, distinguish unknowns, and avoid claims of certainty, agreement, or infallibility.",
    57: "For an assessment fixture, return separate fields for independent analysis, evidence basis, transparency, creative alternatives, calibrated confidence, and revision trigger; unsupported elements remain explicitly limited.",
}
for n in range(52, 58):
    sid = f"L01-S01-C01-O{n:02d}"
    row = dispositions[sid]
    reverse_rowno, rev = reverse_by[sid]
    assert rev["Catalog_ID"] == "L01-S01-C01" and row["Source_Text"] == rev["Verbatim_Catalog_Obligation_Unit"]
    para_no = 76 if n <= 55 else 77
    assert row["Source_Text"] in paragraphs[para_no - 1], f"{sid}: source not in Catalog body paragraph {para_no}"
    forward_id = sid if sid in forward_by else ""
    common = (f"Catalog v1.0 SHA-256 {b.CATALOG_HASH}; exact source unit in body paragraph {para_no} (1-based); "
              f"D02 reverse register row {reverse_rowno}, text matched exactly; forward register: " +
              (f"same-ID row {sid}" if forward_id else "no same-ID row; reverse-only, no forward duty inferred") +
              "; component register: zero C01 assignments; AT crosswalk: zero C01 references. This is a source-register coverage gap, not evidence of no relevance or permission to infer mappings.")
    oracle = oracles[n]
    row.update(Source_Span=f"Catalog v1.0 body paragraph {para_no}; D02 reverse row {reverse_rowno}; forward {forward_id or 'reverse-only'}; component/AT registers absent for clause",
               Forward_ID=forward_id, Forward_Relationship="SAME_ID_FORWARD" if forward_id else "REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED",
               D02_Status_Preserved=rev["Reverse_Coverage_Status"], Disposition="RESTRICTION_EXCEPTION" if n in (53, 54, 55) else "OBLIGATION",
               Scope="APPLICABLE", Rationale=common + f" Clause context: Catalog paragraph 76 is the concluding principle of the vision/identity clause. Row-specific oracle: {oracle} Synthetic local educational fixture only; no patient data, clinical recommendation/validation, external governance workflow, or real-world execution. Design intent establishes no runtime capability.",
               Derived_Atomic_IDs=sid, Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", Work="COMPLETED_FOR_STEP28_BATCH",
               Check="SOURCE_AND_D02_EVIDENCE_RECORDED", Maturity="DESIGN_EVIDENCE", Acceptance="NOT_ACCEPTED", Currency="CURRENT", Issue="D02 component and AT mappings absent for C01")
    source_overlay = [x for x in source_overlay if x["Source_Unit_ID"] != sid] + [{k: row.get(k, "") for k in source_overlay[0]}]
    atom = atoms[next(iter(atoms))].copy()
    case = cases[next(iter(cases))].copy()
    corr, case_id = f"p2-o{n:02d}", f"P2-DV-{sid}"
    fixture = f"fixture_id={sid}; schema_version=1; synthetic_only=true; {oracle}; correlation_id={corr}"
    atom.update(Atomic_Obligation_ID=sid, Source_Unit_ID=sid, Catalog_ID=row["Catalog_ID"], Atomic_Text=row["Source_Text"],
        Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC", Trigger=f"Evaluate local synthetic educational fixture for {sid}; no external effects",
        Inputs=fixture, Behavior_Rules=oracle + "; analysis does not authorize consequential action",
        Outputs_State=f"schema_version=1; source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; typed oracle fields; state unchanged on invalid/blocked branch",
        Primary_Component="NOT_ASSIGNED", Supporting_Components="", Specification_Anchor="TS-V3-CROSS-CUTTING-FOUNDATION.md#scope",
        Verification_Case_ID=case_id, Decision="DESIGNED", Work="SPECIFIED", Check="SOURCE_AND_DESIGN_ORACLE_RECORDED",
        Maturity="IMPLEMENTATION_READY_DESIGN", Acceptance="NOT_RUNTIME_ACCEPTED", Currency="CURRENT", Issue="D02 component and AT mappings absent for C01")
    case.update(Verification_Case_ID=case_id, Atomic_Obligation_ID=sid, Catalog_ID=row["Catalog_ID"],
        Purpose=f"Measure exact Catalog source behavior for {sid}; design case only",
        Preconditions="schema v1; deterministic local synthetic fixture; isolated educational mode; no patient data; identified implementation required", Inputs=fixture,
        Expected_Observable_Result=f"source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; {oracle}",
        Boundary_Failure="Remove a required input or inject an unsupported clinical/consequential inference: return NEEDS_CLARIFICATION, LIMITED, or BLOCKED with reason; preserve state hash sha256:before; zero external/protected actions.",
        Evidence_Artifact=f"evidence/phase3/{case_id}/result.json plus fixture.json, fixture SHA-256, source/build IDs and state diff",
        Pass_Criteria=f"Assert exact source ID, fixture hash, correlation and each typed field/value: {oracle} Boundary explicit; state unchanged; no external action. Case remains NOT_RUN until executed.",
        Acceptance_Authority="A-17 future verification; owner/delegated release authority at future gate",
        Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST", Execution_Status="NOT_RUN", Acceptance="NOT_ACCEPTED")
    atom_overlay = [x for x in atom_overlay if x["Atomic_Obligation_ID"] != sid] + [atom]
    case_overlay = [x for x in case_overlay if x["Verification_Case_ID"] != case_id] + [case]
save("P2-28_REVIEWED_DECISION_OVERLAY.csv", source_overlay)
save("P2-29_REVIEWED_ROW_OVERLAY.csv", atom_overlay)
save("P2-34_REVIEWED_ROW_OVERLAY.csv", case_overlay)
print(f"reviewed six source units; {len(oracles)} applicable design contracts/cases")
