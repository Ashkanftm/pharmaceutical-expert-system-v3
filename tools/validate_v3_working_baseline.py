"""Validate structural links in the bounded V.3 working baseline."""
import csv, hashlib, json, sys
from pathlib import Path

root=Path(__file__).resolve().parents[1]
base=root/'evidence/subplan_a/v3_working_baseline'
def rows(name):
 with (base/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
topics=rows('d02_topics_v3_working.csv');opens=rows('d02_open_items_v3_working.csv');components=rows('d04_components_v3_working.csv');reqs=rows('requirements_architecture_v3_working.csv');clauses=rows('clause_matrix_v3_working.csv')
fail=[]
def exact_ids(rows,field,expected,label):
 got=[r[field] for r in rows]
 if len(got)!=len(expected) or set(got)!=set(expected) or len(set(got))!=len(got):fail.append(label+' IDs/count')
exact_ids(topics,'topic_key',[f'AT-{x:03d}' for x in range(1,26)],'D02 topics')
exact_ids(opens,'issue_id',[f'D02-OPEN-{x:02d}' for x in range(1,6)],'D02 open')
exact_ids(components,'component_id',[f'A-{x:02d}' for x in range(1,18)],'D04 components')
exact_ids(reqs,'requirement_id',[f'V3-R{x:02d}' for x in range(1,7)],'V3 requirements')
prior=root/'evidence/subplan_a/remediation_20261027T134255+0330/clause_matrix_candidate_corrected_v1.csv'
with prior.open(encoding='utf-8-sig',newline='') as f:old=list(csv.DictReader(f))
exact_ids(clauses,'clause_id',[r['Original_Matrix_ID'] for r in old],'Catalog clauses')
changed=[]
for r,o in zip(clauses,old):
 if r['clause_id']!=o['Original_Matrix_ID']:fail.append('clause order changed');break
 if r['v3_working_text']!=o['Exact_Source_Wording']:changed.append(r['clause_id'])
 if r['historical_matrix_text_sha256']!=hashlib.sha256(o['Exact_Source_Wording'].encode()).hexdigest():fail.append('historical text hash '+r['clause_id'])
if set(changed)!={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}:fail.append('corrected clauses '+str(changed))
topic_ids={r['topic_key'] for r in topics};comp_ids={r['component_id'] for r in components};inv_ids={f'D04-INVARIANT-{x:02d}' for x in range(1,11)}
for r in reqs:
 for field,valid in [('d02_inputs',topic_ids),('d04_components',comp_ids),('d04_invariants',inv_ids)]:
  missing=set(r[field].split('|'))-valid
  if missing:fail.append(r['requirement_id']+' missing '+field+':'+str(missing))
 if r['work_package']!='WP-V3-01' or not r['acceptance_criterion']:fail.append('requirement package/criterion '+r['requirement_id'])
for r in components:
 if set(r['v3_invariant_allocation'].split('|'))-inv_ids:fail.append('bad invariant '+r['component_id'])
 if r['implemented_evidence']!='UNVERIFIED':fail.append('inferred implementation '+r['component_id'])
summary={'topics':len(topics),'open_items':len(opens),'components':len(components),'requirements':len(reqs),'clauses':len(clauses),'corrected_clauses':changed,'failures':fail}
(base/'validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary));sys.exit(1 if fail else 0)
