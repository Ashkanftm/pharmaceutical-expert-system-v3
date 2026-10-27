import csv,json,hashlib,sys
from pathlib import Path
p=Path(__file__).parent; failures=[]
def rows(name):
 with (p/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
base=rows('clause_matrix_candidate_corrected_v1.csv'); ids=[r['Original_Matrix_ID'] for r in base]
if len(base)!=174 or len(set(ids))!=174:failures.append(f'clause count/unique IDs: {len(base)}/{len(set(ids))}')
if len(rows('d02_topic_coverage_candidate_v1.csv'))!=25:failures.append('topic count != 25')
if len(rows('d02_open_items_candidate_v1.csv'))!=5:failures.append('open item count != 5')
if len(rows('d04_component_traceability_candidate_v1.csv'))!=17:failures.append('component count != 17')
if len(rows('d04_contract_traceability_candidate_v1.csv'))!=9:failures.append('contract count != 9')
if len(rows('d04_invariant_traceability_candidate_v1.csv'))!=10:failures.append('invariant count != 10')
diff=rows('clause_discrepancy_report_candidate_v1.csv')
if {r['clause_id'] for r in diff}!={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}:failures.append('clause discrepancy IDs differ')
if any(r['disposition']!='UNRESOLVED_AUTHORITY; candidate text only' for r in diff):failures.append('unresolved status changed')
for r in base:
 if r['Original_Matrix_ID'] in {x['clause_id'] for x in diff} and not r['Remediation_Candidate_Wording']:failures.append('missing candidate wording '+r['Original_Matrix_ID'])
summary={'candidate_clause_rows':len(base),'unique_clause_ids':len(set(ids)),'candidate_discrepancies':len(diff),'topics':len(rows('d02_topic_coverage_candidate_v1.csv')),'open_items':len(rows('d02_open_items_candidate_v1.csv')),'components':len(rows('d04_component_traceability_candidate_v1.csv')),'contracts':len(rows('d04_contract_traceability_candidate_v1.csv')),'invariants':len(rows('d04_invariant_traceability_candidate_v1.csv')),'failures':failures}
(p/'candidate_validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary));sys.exit(1 if failures else 0)
