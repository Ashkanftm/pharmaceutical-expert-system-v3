"""Record the bounded Wave 3 Catalog source review and dependent designs."""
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

def main():
    source = {r["Source_Unit_ID"]: r for r in load("P2-28_SOURCE_UNIT_DISPOSITIONS.csv")}
    reverse = b.read("reverse")
    forward = b.read("forward")
    components = b.read("components")
    forward_by = {r["Obligation_ID"]: r for r in forward}
    reverse_by = {r["Obligation_ID"]: (i + 2, r) for i, r in enumerate(reverse)}
    cat = Path("Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx")
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(cat) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paragraphs = ["".join(t.text or "" for t in p.findall(".//w:t", ns)) for p in root.findall(".//w:body/w:p", ns)]
    # Each list item follows source-register order. It is a row-specific design
    # oracle, not a claim of runtime behavior.
    meaning = {
      "L01-S04-C08-O03": "For synthetic recovery request recover-08, declare feasibility=UNKNOWN and authorization=UNVERIFIED; return RECOVERY_BLOCKED with both reasons, preserve state hash sha256:fixture08-before, and perform zero recovery actions.",
      "L01-S05-C01-O01": "For query q-501, retrieved text is only a lexical match and omits constraint dose_form=oral; return CONTEXT_MISMATCH, list the omitted constraint, and do not emit it as an answer.",
      "L01-S05-C01-O02": "For fixture answer A-502, fluency=0.99, prior_similarity=0.98, model_agreement=3/3, but supporting_evidence=0; return VALIDITY_UNESTABLISHED and do not infer understanding or correctness.",
      "L01-S05-C02-O01": "For record R-521 preserve typed items observed=temperature:22C, assumption=probe calibrated, inference=stable at sample time, hypothesis=drift after 1h, conclusion=not established; never merge these labels.",
      "L01-S05-C02-O02": "For dataset D-522 with n=1 and no validation method, report the proposed relationship as UNTESTED_HYPOTHESIS, confidence=UNASSESSED, verified_fact=false.",
      "L01-S05-C03-O01": "For synthetic claim C-531 requiring current guidance, rank source S1 dated 2026-10-01 as current and directly applicable over S2 dated 2019-01-01 and tangential; record quality, applicability and selection reasons.",
      "L01-S05-C03-O02": "For claim C-532 and retrieved source S2, citation is present but passage entailment=false; return SOURCE_DOES_NOT_SUPPORT_CLAIM and retain the citation only as retrieved context.",
      "L01-S05-C04-O01": "For project P-541 create tasks T1(input=brief, output=scope, deps=none), T2(input=scope, output=design, deps=T1), T3(input=design, output=review, deps=T2); mark each complete only when its named output exists.",
      "L01-S05-C04-O02": "For project P-542, T2 depends on T1 version 4 but only version 3 exists; return BLOCKED_STALE_DEPENDENCY, retain owner T1, schedule no duplicate task and do not start T2.",
      "L01-S05-C05-O01": "For synthetic task Q-551 with no patient data, compare local tool L (quality=meets, privacy=local, latency=2s, cost=1 unit, licence=permitted) to remote tool R (privacy=unknown); select L and record each criterion.",
      "L01-S05-C05-O02": "For available tool T-552 returning timeout after 3s and permission=unverified, return TOOL_UNAVAILABLE_AND_UNAUTHORIZED, mark result absent and perform no retry or external action.",
      "L01-S05-C06-O01": "For synthetic task Q-561 low complexity, low error impact, quality target=basic, select 1 stage and 1 fixture; for high impact task Q-562 select 3 review stages and 2 independent fixtures, recording the input factors.",
      "L01-S05-C06-O02": "For optimization proposal Q-572 saving 40% latency but omitting required source coverage, reject optimization with REQUIRED_COVERAGE_FAILED and preserve quality threshold=100%.",
      "L01-S05-C07-O01": "For high-importance result R-581, generator G emits value=12; independent evaluator E recomputes 5+7=12 and records evaluator_id distinct from generator_id.",
      "L01-S05-C07-O02": "For result R-582, compare computed value=14 against fixture criterion=12; return CHECK_FAILED with delta=2 and source evidence ref=fixture582.",
      "L01-S05-C07-O03": "For design record R-583 with no evaluator execution evidence, status remains INDEPENDENCE_DESIGNED_NOT_DEMONSTRATED; prohibit implemented or validated claims.",
      "L01-S05-C08-O01": "For sources S1 and S2 that disagree (effect=+2 versus effect=-1), output both bases, disagreement, assumption=matched populations, uncertainty=high and options A/B without suppressing either.",
      "L01-S05-C08-O02": "For high-risk synthetic scenario Q-592, output recommendation=defer, decision_authority=user, model_limit=fixture-only evidence, specialist_review=required; do not mark a decision made.",
    }
    source_overlay = load("P2-28_REVIEWED_DECISION_OVERLAY.csv")
    atom_overlay = load("P2-29_REVIEWED_ROW_OVERLAY.csv")
    case_overlay = load("P2-34_REVIEWED_ROW_OVERLAY.csv")
    atoms = {r["Atomic_Obligation_ID"]: r for r in load("P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv")}
    cases = {r["Atomic_Obligation_ID"]: r for r in load("P2-34_DESIGN_VERIFICATION_CASES.csv")}
    ids = list(meaning)
    assert len(ids) == 18 and all(i in source for i in ids)
    for sid in ids:
        row = source[sid]
        idx, rev = reverse_by[sid]
        clause = row["Catalog_ID"]
        heading = next(i for i,p in enumerate(paragraphs) if p.startswith(clause + " "))
        assert row["Source_Text"] in paragraphs[heading + 1], sid
        assert any(c["Catalog_ID"] == clause for c in components)
        fwd = forward_by.get(sid)
        assert fwd is not None, sid
        # C08-O03 is reviewed with its C08 sibling obligations, whose exact
        # combined paragraph is the source basis for the 3-part clause.
        rationale = (
          f"Reviewed exact source unit in Catalog v1.0 clause {clause}, combined paragraph {heading+2} (1-based); D02 reverse CSV row {idx}, same-ID forward {sid}, and clause-level component register. "
          f"The paragraph context is: {paragraphs[heading+1]} D02 mappings are candidate lineage, not acceptance. {meaning[sid]} V3 boundary: synthetic local educational fixtures only; no patient data, clinical recommendation/validation, or external governance workflow."
        )
        contextual_example = sid == "L01-S05-C07-O02"
        if contextual_example:
            rationale += " This source unit explicitly introduces examples of the preceding independent-evaluation duty; it does not create a separate required evaluation mechanism. Retain as clause context, with realization covered by C07-O01."
        row.update(Source_Span=f"Catalog v1.0 combined body paragraph {heading+2}; D02 reverse CSV row {idx}; forward {sid}; component register {clause}", Disposition="CONTEXT_RATIONALE" if contextual_example else "OBLIGATION", Scope="TRACE_ONLY" if contextual_example else "APPLICABLE", Rationale=rationale, Derived_Atomic_IDs="" if contextual_example else sid, Decision="ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION", Work="COMPLETED_FOR_STEP28_BATCH", Check="SOURCE_AND_D02_EVIDENCE_RECORDED", Maturity="DESIGN_EVIDENCE", Acceptance="NOT_ACCEPTED", Currency="CURRENT", Issue="NONE")
        source_overlay = [x for x in source_overlay if x["Source_Unit_ID"] != sid] + [{k:row.get(k,"") for k in source_overlay[0]}]
        if contextual_example:
            continue
        a = atoms[sid].copy(); v = cases[sid].copy()
        primary, support = b.primary_for(fwd)
        case_id = "P2-DV-" + sid
        spec = b.SPEC[primary]
        vals = meaning[sid]
        a.update(Atomic_Obligation_ID=sid, Source_Unit_ID=sid, Catalog_ID=clause, Atomic_Text=row["Source_Text"], Lineage="SOURCE_UNIT_RETAINED_AS_ATOMIC", Trigger=f"Synthetic educational fixture invokes {sid}; no external effects", Inputs=f"fixture_id={sid}; schema_version=1; synthetic_only=true; input={vals}; correlation_id=wave3-{sid[-5:]}", Behavior_Rules=vals, Outputs_State=f"schema_version=1; source_id={sid}; fixture_hash=SHA256(fixture); correlation_id=wave3-{sid[-5:]}; expected={vals}; state unchanged on denied/invalid branch", Primary_Component=primary, Supporting_Components=";".join(support), Specification_Anchor=spec, Verification_Case_ID=case_id, Decision="DESIGNED", Work="SPECIFIED", Check="STATIC_VALIDATION_PENDING", Maturity="IMPLEMENTATION_READY_DESIGN", Acceptance="NOT_RUNTIME_ACCEPTED")
        v.update(Verification_Case_ID=case_id, Atomic_Obligation_ID=sid, Catalog_ID=clause, Purpose=f"Verify synthetic source-specific design oracle for {sid}", Preconditions="schema v1; deterministic local synthetic fixture; no patient data; no clinical use; isolated environment", Inputs=a["Inputs"], Expected_Observable_Result=f"source_id={sid}; schema_version=1; {vals}; execution_status=NOT_RUN; acceptance=NOT_ACCEPTED", Boundary_Failure=f"For {sid}, remove required evidence or set authorization=unverified: return NEEDS_REVIEW or BLOCKED, preserve state hash sha256:before, execute zero protected/external actions.", Evidence_Artifact=f"evidence/phase3/{case_id}/result.json plus fixture.json, fixture SHA-256, source/build IDs and state diff", Pass_Criteria=f"Assert exact source_id={sid}, all listed fixture values and expected status, schema_version=1, matching fixture hash and correlation ID; boundary branch has zero side effects. Execution remains NOT_RUN until actually performed.", Acceptance_Authority="A-17 records future verification; owner or delegated release authority accepts at the applicable future gate.", Case_Type="DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST", Execution_Status="NOT_RUN", Acceptance="NOT_ACCEPTED")
        atom_overlay = [x for x in atom_overlay if x["Atomic_Obligation_ID"] != sid] + [a]
        case_overlay = [x for x in case_overlay if x["Verification_Case_ID"] != case_id] + [v]
    b.write_csv(E/"P2-28_REVIEWED_DECISION_OVERLAY.csv", source_overlay)
    b.write_csv(E/"P2-29_REVIEWED_ROW_OVERLAY.csv", atom_overlay)
    b.write_csv(E/"P2-34_REVIEWED_ROW_OVERLAY.csv", case_overlay)

if __name__ == "__main__": main()
