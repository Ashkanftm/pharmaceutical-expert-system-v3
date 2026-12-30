"""Author Wave 12 source dispositions and design evidence with duplicate guards."""
import csv, hashlib, json, sys, zipfile, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_phase2_closure as b
E=b.OUT
def load(name):
    with (E/name).open(encoding='utf-8', newline='') as f: return list(csv.DictReader(f))
def save(name, rows): b.write_csv(E/name, rows)
reverse, forward, components, topics = (b.read(x) for x in ('reverse','forward','components','at'))
dec=load('P2-28_SOURCE_UNIT_DISPOSITIONS.csv'); ov=load('P2-28_REVIEWED_DECISION_OVERLAY.csv')
ao=load('P2-29_REVIEWED_ROW_OVERLAY.csv'); co=load('P2-34_REVIEWED_ROW_OVERLAY.csv')
reviewed={r['Source_Unit_ID'] for r in ov if r.get('Decision')=='ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION'}
uncovered=[(i+2,r) for i,r in enumerate(reverse) if r['Obligation_ID'] not in reviewed]
batch=uncovered[:20]
expected=[(159,'L01-S01-C02-O101'),(160,'L01-S01-C03-O01')]+[(n+160,f'L01-S01-C04-O{n:02d}') for n in range(1,19)]
assert [(rn,r['Obligation_ID']) for rn,r in batch]==expected, 'actual reverse-register next 20 differs from confirmed sequence'
ids=[r['Obligation_ID'] for _,r in batch]
assert not (set(ids)&reviewed), 'duplicate reviewed IDs; no writes'
rb={r['Obligation_ID']:(i+2,r) for i,r in enumerate(reverse)}; fids={r['Obligation_ID'] for r in forward}
cat=Path('Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(cat) as z: root=ET.fromstring(z.read('word/document.xml'))
paras=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in root.findall('.//w:body/w:p',ns)]
six=[f'L01-S02-C0{c}-O0{o}' for c in range(1,4) for o in range(1,3)]
missing={name:[sid for sid in six if sid not in {r[key] for r in load(name)}] for name,key in [('P2-29_REVIEWED_ROW_OVERLAY.csv','Atomic_Obligation_ID'),('P2-34_REVIEWED_ROW_OVERLAY.csv','Atomic_Obligation_ID')]}
assert not any(sid in {r['Source_Unit_ID'] for r in ov} for sid in ids)
trace={'L01-S01-C02-O101','L01-S01-C03-O01','L01-S01-C04-O01','L01-S01-C04-O05'}
na=[]; nc=[]; nd=[]; atom_seed=load('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')[0]; case_seed=load('P2-34_DESIGN_VERIFICATION_CASES.csv')[0]
for sid in ids:
    row=next(x for x in dec if x['Source_Unit_ID']==sid); rn,rr=rb[sid]
    assert row['Source_Text']==rr['Verbatim_Catalog_Obligation_Unit']
    if sid=='L01-S01-C03-O01':
        hits=[]; pn=143; pctx='Catalog v1.0 body paragraphs 142-162 contain the C03 clause body; reverse source unit is an explicit extraction placeholder, not the clause text.'
    else:
        hits=[i for i,p in enumerate(paras) if row['Source_Text'] in p]
        assert hits, f'no exact Catalog context: {sid}'
        pn=hits[0]+1; pctx=paras[hits[0]]
    crows=[x for x in components if x['Catalog_ID']==rr['Catalog_ID']]; trows=[x for x in topics if x['Catalog_ID']==rr['Catalog_ID']]
    scope='TRACE_ONLY' if sid in trace else 'APPLICABLE'
    if sid=='L01-S01-C03-O01': scope='TRACE_ONLY'
    disp='CONTEXT_RATIONALE' if scope=='TRACE_ONLY' else 'OBLIGATION'
    oracle=(f'For synthetic fixture {sid}, report the source-grounded outcome for: {row["Source_Text"]}; include source ID, fixture hash, correlation ID, and explicit evidence/uncertainty fields.')
    context=(f'Catalog v1.0 SHA-256 {b.CATALOG_HASH}; exact source contained in body paragraph {pn} (1-based) where available; D02 reverse row {rn}, exact text matched; forward {sid if sid in fids else "absent/reverse-only"}; component evidence: {len(crows)} same-clause rows; AT evidence: {len(trows)} same-clause topic rows; these are clause-level context only and no unit-level AT or component assignment is inferred.')
    if sid=='L01-S01-C02-O101': reason='Administrative status assertion only; Catalog paragraph 140 records owner approval and does not impose a system behavior. Retained as trace context; no atom/case.'
    elif sid=='L01-S01-C03-O01': reason='Reverse-register source text is an extraction placeholder. Catalog clause body is visible in paragraphs 144-161, but this source unit does not identify an atomic duty; explicit exception pending source-unit reconciliation, no atom/case.'
    elif sid=='L01-S01-C04-O01': reason='Catalog clause heading identifies the subject but imposes no independent behavior; context-only trace.'
    elif sid=='L01-S01-C04-O05': reason='Catalog states that success has eleven complementary dimensions; this structural label does not identify a separate measurable duty beyond its child source units; context-only trace.'
    else: reason='Source sentence states a distinct project-success criterion. Design checks the criterion using a deterministic synthetic fixture and explicit observable fields; case is design-only and does not claim implementation or acceptance.'
    row.update(Source_Span=f'Catalog v1.0 body paragraph {pn}; D02 reverse row {rn}; forward {sid if sid in fids else "reverse-only"}; component and AT clause rows reviewed',Forward_ID=sid if sid in fids else '',Forward_Relationship='SAME_ID_FORWARD' if sid in fids else 'REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED',D02_Status_Preserved=rr['Reverse_Coverage_Status'],Disposition=disp,Scope=scope,Rationale=context+f' Catalog context: {pctx} Disposition: {reason}'+(f' Measurable design oracle: {oracle} Synthetic local educational fixture only; no patient data, clinical recommendation/validation, external governance workflow, or real-world execution.' if scope=='APPLICABLE' else ''),Derived_Atomic_IDs=sid if scope=='APPLICABLE' else '',Decision='ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION',Work='COMPLETED_FOR_STEP28_BATCH',Check='SOURCE_AND_D02_EVIDENCE_RECORDED',Maturity='DESIGN_EVIDENCE',Acceptance='NOT_ACCEPTED',Currency='CURRENT',Issue='Source review is not semantic acceptance; no component/AT unit assignment')
    nd.append({k:row.get(k,'') for k in ov[0]})
    if scope!='APPLICABLE': continue
    cid=f'P2-DV-{sid}'; corr=f'p2-{sid.lower()}'; fixture=f'fixture_id={sid}; schema_version=1; synthetic_only=true; {oracle}; correlation_id={corr}'
    a=atom_seed.copy(); c=case_seed.copy()
    a.update(Atomic_Obligation_ID=sid,Source_Unit_ID=sid,Catalog_ID=row['Catalog_ID'],Atomic_Text=row['Source_Text'],Lineage='SOURCE_UNIT_RETAINED_AS_ATOMIC',Trigger='Evaluate a deterministic synthetic project-success fixture; zero external effects',Inputs=fixture,Behavior_Rules=oracle+'; compare only the stated criterion; do not infer implemented capability from the claim',Outputs_State=f'source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; structured criterion result; preserve state on blocked/invalid input',Primary_Component='NOT_ASSIGNED',Supporting_Components='',Specification_Anchor='TS-V3-QUALITY.md#acceptance-and-verification',Verification_Case_ID=cid,Decision='DESIGNED',Work='SPECIFIED',Check='SOURCE_AND_DESIGN_ORACLE_RECORDED',Maturity='IMPLEMENTATION_READY_DESIGN',Acceptance='NOT_RUNTIME_ACCEPTED',Currency='CURRENT',Issue='D02 component recommendations remain candidates; Step 30 not started')
    c.update(Verification_Case_ID=cid,Atomic_Obligation_ID=sid,Catalog_ID=row['Catalog_ID'],Purpose=f'Measure Catalog project-success criterion for {sid}; design case only',Preconditions='Schema v1 deterministic synthetic local educational fixture; no implementation presumed; no patient data',Inputs=fixture,Expected_Observable_Result=f'source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; structured criterion result with evidence and uncertainty; {oracle}',Boundary_Failure='Missing/unsupported input returns NEEDS_CLARIFICATION, LIMITED, or BLOCKED with reason; preserve pre-state hash; zero external/protected actions.',Evidence_Artifact=f'future evidence/phase3/{cid}/result.json with fixture hash and source/build identifiers',Pass_Criteria=f'Assert source ID, fixture hash, correlation ID, structured source-grounded criterion result, and evidence/uncertainty fields; NOT_RUN until executed.',Acceptance_Authority='A-17 future verification; owner/delegated release authority',Case_Type='DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST',Execution_Status='NOT_RUN',Acceptance='NOT_ACCEPTED')
    na.append(a); nc.append(c)
assert len({r['Source_Unit_ID'] for r in nd})==20 and len({r['Atomic_Obligation_ID'] for r in na})==len(na) and len({r['Verification_Case_ID'] for r in nc})==len(nc)
ov=[x for x in ov if x['Source_Unit_ID'] not in ids]+nd; ao=[x for x in ao if x['Atomic_Obligation_ID'] not in ids]+na; co=[x for x in co if x['Atomic_Obligation_ID'] not in ids]+nc; dec=[x for x in dec if x['Source_Unit_ID'] not in ids]+nd
save('P2-28_SOURCE_UNIT_DISPOSITIONS.csv',dec); save('P2-28_REVIEWED_DECISION_OVERLAY.csv',ov); save('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv',load('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')+na); save('P2-29_REVIEWED_ROW_OVERLAY.csv',ao); save('P2-34_DESIGN_VERIFICATION_CASES.csv',load('P2-34_DESIGN_VERIFICATION_CASES.csv')+nc); save('P2-34_REVIEWED_ROW_OVERLAY.csv',co)
print(json.dumps({'reviewed':len(nd),'applicable':len(na),'trace_only':len(nd)-len(na),'first':expected[0],'last':expected[-1],'legacy_missing':missing},ensure_ascii=False))
