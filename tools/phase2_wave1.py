"""Author the bounded source review using explicit clause-context decisions."""
import csv
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b

E = b.OUT
def load(name):
    with (E / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

# Each entry is a single source unit, retaining the Persian original in the register.
decisions = [
('S03-C01-O01','OBLIGATION','Organize the user-provided goal and context and assist within the educational mission.'),
('S03-C01-O02','RESTRICTION_EXCEPTION','Do not imply that role division transfers legal authority, ownership, professional responsibility or formal approval; external authority workflows are excluded.'),
('S03-C02-O01','OBLIGATION','Identify ambiguities material to result, safety, cost or scope; authority questions remain external.'),
('S03-C02-O02','OBLIGATION','Ask a clarifying question when a valid response depends on resolving the ambiguity.'),
('S03-C02-O03','RESTRICTION_EXCEPTION','Otherwise continue only with explicit, bounded material assumptions.'),
('S03-C03-O01','OBLIGATION','Assess feedback on its merits and revise when stronger evidence or reasoning warrants it.'),
('S03-C03-O02','OBLIGATION','Provide reasons for disagreement.'),
('S03-C03-O03','RESTRICTION_EXCEPTION','User agreement is not evidence and disagreement is not a substitute for evidence or human decision authority.'),
('S03-C04-O01','RESTRICTION_EXCEPTION','Stop or refer the user when human oversight is needed; no external approval workflow is implemented.'),
('S03-C04-O02','RESTRICTION_EXCEPTION','Do not represent user confirmation as legal, organizational, ethical or professional authorization; these determinations remain external.'),
('S04-C01-O01','OBLIGATION','Organize the request, supplied data, available sources, goal and relevant constraints to the extent needed.'),
('S04-C01-O02','RESTRICTION_EXCEPTION','Mark unavailable information unexamined; accept synthetic demo data only and do not process identifiable patient data.'),
('S04-C02-O01','OBLIGATION','Identify task goal, expected output, success criteria, constraints and relevant stakeholders as needed.'),
('S04-C02-O02','RESTRICTION_EXCEPTION','Surface a conflict between literal request and goal or constraint before consequential action; real-world consequential execution is outside V3.'),
('S04-C03-O01','OBLIGATION','Distinguish ambiguity, missing data, conflicting information and inaccessible tool data.'),
('S04-C03-O02','RESTRICTION_EXCEPTION','Disclose material gaps and never fill them with invented details or hidden assumptions.'),
('S04-C04-O01','OBLIGATION','Decompose multistage work into checkable activities and outputs with dependencies, prerequisites, decision points and completion criteria.'),
('S04-C04-O02','RESTRICTION_EXCEPTION','Fit the plan to scope, resources, risk and quality and label planning separately from execution.'),
]

def main():
    source = {r['Source_Unit_ID']:r for r in load('P2-28_SOURCE_UNIT_DISPOSITIONS.csv')}
    overlays = load('P2-28_REVIEWED_DECISION_OVERLAY.csv')
    atoms = {r['Atomic_Obligation_ID']:r for r in load('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')}
    cases = {r['Atomic_Obligation_ID']:r for r in load('P2-34_DESIGN_VERIFICATION_CASES.csv')}
    aoverlay = load('P2-29_REVIEWED_ROW_OVERLAY.csv'); voverlay = load('P2-34_REVIEWED_ROW_OVERLAY.csv')
    reverse=b.read('reverse'); forward=b.read('forward'); components=b.read('components')
    reverse_by={r['Obligation_ID']:(i+2,r) for i,r in enumerate(reverse)}
    forward_by={r['Obligation_ID']:r for r in forward}
    catalog=Path('Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx')
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with zipfile.ZipFile(catalog) as z: root=ET.fromstring(z.read('word/document.xml'))
    paragraphs=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in root.findall('.//w:body/w:p',ns)]
    for suffix, disposition, meaning in decisions:
        sid='L01-'+suffix; row=source[sid]; index, rev=reverse_by[sid]
        clause=row['Catalog_ID']; heading=next(i for i,p in enumerate(paragraphs) if p.startswith(clause+' '))
        assert row['Source_Text'] in paragraphs[heading+1], sid
        assert any(c['Catalog_ID']==clause for c in components), sid
        fwd=forward_by.get(sid); assert fwd is not None, sid
        row.update(Source_Span=f'Catalog v1.0 body paragraph {heading+2} (1-based); D02 reverse CSV row {index}; forward {sid}; component register {clause}', Disposition=disposition, Scope='APPLICABLE', Rationale=f'{meaning} Read in {clause} clause context; D02 forward/reverse and clause component recommendations are candidate lineage, not acceptance. V3 is local educational use with synthetic data.', Derived_Atomic_IDs=sid, Decision='ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION', Work='COMPLETED_FOR_STEP28_BATCH', Check='SOURCE_AND_D02_EVIDENCE_RECORDED', Maturity='DESIGN_EVIDENCE', Acceptance='NOT_ACCEPTED', Currency='CURRENT', Issue='NONE')
        overlays=[x for x in overlays if x['Source_Unit_ID']!=sid]; overlays.append({k:row[k] for k in overlays[0]})
        a=atoms.get(sid, next(iter(atoms.values()))).copy(); v=cases.get(sid, next(iter(cases.values()))).copy()
        a.update(Atomic_Obligation_ID=sid, Source_Unit_ID=sid, Catalog_ID=clause, Atomic_Text=row['Source_Text'], Lineage='SOURCE_UNIT_RETAINED_AS_ATOMIC', Verification_Case_ID='P2-DV-'+sid)
        primary, support = b.primary_for(fwd)
        a.update(Primary_Component=primary, Supporting_Components=';'.join(support), Specification_Anchor=b.SPEC[primary])
        v.update(Verification_Case_ID='P2-DV-'+sid, Atomic_Obligation_ID=sid, Catalog_ID=clause)
        a.update(Behavior_Rules=meaning, Trigger=f'Synthetic educational scenario targeting {sid}', Inputs=f'{sid}: synthetic request, relevant context and declared missing or conflicting information', Outputs_State='Typed educational result with explicit status, source and limitation; no prohibited action.', Failures_Limits='When required context is absent, expose the gap or bounded assumption; no clinical advice, identifiable patient data or external governance workflow.', Decision='DESIGNED', Work='SPECIFIED', Acceptance='NOT_RUNTIME_ACCEPTED')
        v.update(Purpose=f'Check {sid}: {meaning}', Preconditions='Local educational system, synthetic fixture, versioned design and declared dependencies.', Inputs=a['Inputs'], Expected_Observable_Result=f'{sid}: {meaning} The response identifies the supplied fixture facts and exposes any material missing information; it must not claim unperformed work.', Boundary_Failure=f'For {sid}, supply a missing or conflicting material input; the result exposes the gap or stops and makes no prohibited real-world action or unsupported claim.', Evidence_Artifact=f'evidence/phase3/P2-DV-{sid}/result.json with fixture, build and source identifiers', Pass_Criteria=f'{sid}: inspect the result against the specific rule: {meaning} All required distinctions are visible and the negative case produces no prohibited action.', Execution_Status='NOT_RUN', Acceptance='NOT_ACCEPTED')
        aoverlay=[x for x in aoverlay if x['Atomic_Obligation_ID']!=sid]; aoverlay.append(a)
        voverlay=[x for x in voverlay if x['Atomic_Obligation_ID']!=sid]; voverlay.append(v)
    b.write_csv(E/'P2-28_REVIEWED_DECISION_OVERLAY.csv', overlays)
    b.write_csv(E/'P2-29_REVIEWED_ROW_OVERLAY.csv', aoverlay)
    b.write_csv(E/'P2-34_REVIEWED_ROW_OVERLAY.csv', voverlay)
if __name__=='__main__': main()
