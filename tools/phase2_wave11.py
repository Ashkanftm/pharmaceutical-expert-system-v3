"""Author a bounded, source-checked Phase 2 wave for the next 20 reverse units."""
import csv, sys, zipfile, xml.etree.ElementTree as ET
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
ids=[r['Obligation_ID'] for r in reverse if r['Obligation_ID'] not in reviewed][:20]
expected=[f'L01-S01-C02-O{n:02d}' for n in range(81,101)]
assert ids==expected, f'next batch mismatch: {ids}'
assert not (set(ids)&reviewed), 'duplicate reviewed IDs; no writes'
rb={r['Obligation_ID']:(i+2,r) for i,r in enumerate(reverse)}; fids={r['Obligation_ID'] for r in forward}
cat=Path('Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(cat) as z: root=ET.fromstring(z.read('word/document.xml'))
paras=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in root.findall('.//w:body/w:p',ns)]
trace={'L01-S01-C02-O83','L01-S01-C02-O91','L01-S01-C02-O98'}
exceptions={'L01-S01-C02-O85','L01-S01-C02-O90','L01-S01-C02-O96'}
na=[]; nc=[]; nd=[]; atom_seed=load('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv')[0]; case_seed=load('P2-34_DESIGN_VERIFICATION_CASES.csv')[0]
for sid in ids:
    row=next(x for x in dec if x['Source_Unit_ID']==sid); rn,rr=rb[sid]
    assert row['Source_Text']==rr['Verbatim_Catalog_Obligation_Unit'] and rr['Catalog_ID']=='L01-S01-C02'
    hits=[i for i,p in enumerate(paras) if row['Source_Text'] in p]; assert hits, f'no exact Catalog context: {sid}'
    pn=hits[0]+1; pctx=paras[pn-1]; pri=b.ids(rr['Recommended_Primary_Component']); sup=b.ids(rr['Recommended_Supporting_Components'])
    assert pri==['A-04'] and set(sup)=={'A-01','A-02','A-09','A-14'}, (sid,pri,sup)
    fid=sid if sid in fids else ''; crows=[x for x in components if x['Catalog_ID']=='L01-S01-C02']; trows=[x for x in topics if x['Catalog_ID']=='L01-S01-C02']
    scope='TRACE_ONLY' if sid in trace else 'APPLICABLE'; disp='CONTEXT_RATIONALE' if scope=='TRACE_ONLY' else ('RESTRICTION_EXCEPTION' if sid in exceptions else 'OBLIGATION')
    oracle=f'For synthetic fixture {sid}, emit a structured result that explicitly addresses this source text: {row["Source_Text"]}'
    context=(f'Catalog v1.0 SHA-256 {b.CATALOG_HASH}; exact source contained in body paragraph {pn} (1-based); D02 reverse row {rn}, exact text matched; forward {fid or "absent/reverse-only"}; component evidence: {len(crows)} C02 rows, recommended primary A-04 and supports A-02/A-01/A-09/A-14; AT evidence: {len(trows)} C02 topic references; no unit-level AT assignment inferred; Step 30 remains open.')
    row.update(Source_Span=f'Catalog v1.0 body paragraph {pn}; D02 reverse row {rn}; forward {fid or "reverse-only"}; component/AT C02 rows reviewed',Forward_ID=fid,Forward_Relationship='SAME_ID_FORWARD' if fid else 'REVERSE_ONLY_NO_FORWARD_DUTY_INFERRED',D02_Status_Preserved=rr['Reverse_Coverage_Status'],Disposition=disp,Scope=scope,Rationale=context+f' Clause context: {pctx} Measurable design oracle: {oracle}. Synthetic local educational fixture; no patient data, clinical recommendation/validation, external governance workflow, or real-world execution.',Derived_Atomic_IDs=sid if scope=='APPLICABLE' else '',Decision='ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION',Work='COMPLETED_FOR_STEP28_BATCH',Check='SOURCE_AND_D02_EVIDENCE_RECORDED',Maturity='DESIGN_EVIDENCE',Acceptance='NOT_ACCEPTED',Currency='CURRENT',Issue='Step 30 component/AT adjudication remains open')
    nd.append({k:row.get(k,'') for k in ov[0]})
    if scope!='APPLICABLE': continue
    cid=f'P2-DV-{sid}'; corr=f'p2-{sid.lower()}'; fixture=f'fixture_id={sid}; schema_version=1; synthetic_only=true; {oracle}; correlation_id={corr}'
    a=atom_seed.copy(); c=case_seed.copy()
    a.update(Atomic_Obligation_ID=sid,Source_Unit_ID=sid,Catalog_ID=row['Catalog_ID'],Atomic_Text=row['Source_Text'],Lineage='SOURCE_UNIT_RETAINED_AS_ATOMIC',Trigger='Evaluate synthetic local educational fixture; zero external effects',Inputs=fixture,Behavior_Rules=oracle+'; design does not authorize consequential action',Outputs_State=f'source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; structured result; preserve state on blocked/invalid input',Primary_Component='NOT_ASSIGNED',Supporting_Components='',Specification_Anchor='TS-V3-APPLICATION.md#command-and-result-boundary',Verification_Case_ID=cid,Decision='DESIGNED',Work='SPECIFIED',Check='SOURCE_AND_DESIGN_ORACLE_RECORDED',Maturity='IMPLEMENTATION_READY_DESIGN',Acceptance='NOT_RUNTIME_ACCEPTED',Currency='CURRENT',Issue='D02 recommendation is candidate only; Step 30 remains open')
    c.update(Verification_Case_ID=cid,Atomic_Obligation_ID=sid,Catalog_ID=row['Catalog_ID'],Purpose=f'Measure Catalog source behavior for {sid}; design case only',Preconditions='Schema v1 deterministic synthetic local educational fixture; implementation not presumed; no patient data',Inputs=fixture,Expected_Observable_Result=f'source_id={sid}; fixture_hash=SHA256(fixture); correlation_id={corr}; {oracle}',Boundary_Failure='Missing/unsupported input returns NEEDS_CLARIFICATION, LIMITED, or BLOCKED with reason; preserve pre-state hash; zero external/protected actions.',Evidence_Artifact=f'future evidence/phase3/{cid}/result.json with fixture hash and source/build identifiers',Pass_Criteria=f'Assert source ID, fixture hash, correlation ID, structured output and source-grounded result; NOT_RUN until executed.',Acceptance_Authority='A-17 future verification; owner/delegated release authority',Case_Type='DESIGN_VERIFICATION_CASE_NOT_EXECUTED_RUNTIME_TEST',Execution_Status='NOT_RUN',Acceptance='NOT_ACCEPTED')
    na.append(a); nc.append(c)
assert len({x['Source_Unit_ID'] for x in nd})==len(nd) and not ({x['Source_Unit_ID'] for x in nd}&reviewed)
assert len({x['Atomic_Obligation_ID'] for x in na})==len(na) and len({x['Verification_Case_ID'] for x in nc})==len(nc)
ov=[x for x in ov if x['Source_Unit_ID'] not in ids]+nd; ao=[x for x in ao if x['Atomic_Obligation_ID'] not in ids]+na; co=[x for x in co if x['Atomic_Obligation_ID'] not in ids]+nc; dec=[x for x in dec if x['Source_Unit_ID'] not in ids]+nd
save('P2-28_SOURCE_UNIT_DISPOSITIONS.csv',dec); save('P2-28_REVIEWED_DECISION_OVERLAY.csv',ov); save('P2-29_REVIEWED_ROW_OVERLAY.csv',ao); save('P2-34_REVIEWED_ROW_OVERLAY.csv',co)
print(f'reviewed {len(nd)} source units; {len(na)} applicable, {len(nd)-len(na)} trace-only; {ids[0]}..{ids[-1]}')
