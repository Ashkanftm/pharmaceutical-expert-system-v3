import csv,hashlib,json,sys
from pathlib import Path
p=Path(__file__).parent; old=p.parent/'remediation_20261027T134255+0330'; failures=[]
def rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
prior=rows(old/'artifact_sha256_manifest.csv'); mismatches=[]
for r in prior:
 f=old/r['File']
 if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest().upper()!=r['Hash'].upper():mismatches.append(r['File'])
expected={'CHECKPOINT.md','clause_discrepancy_report_candidate_v1.csv','clause_matrix_candidate_corrected_v1.csv','clause_source_extract.json','extract_clause_rows.py','L03-S10-C05_diff.json'}
if set(mismatches)!=expected: failures.append('prior manifest mismatch set changed: '+','.join(mismatches))
decision=rows(p/'source_authority_decision_register_candidate_v1.csv')
if [r['decision_id'] for r in decision]!=[f'SA-D{i:02d}' for i in range(1,10)]:failures.append('decision IDs/count')
if decision[0]['current_status']!='VERIFIED_CLOSED_BOUNDED_ARCHIVE_SELECTION':failures.append('bounded archive status')
if any(r['current_status'] not in {'PENDING_AUTHORIZED_DECISION','BLOCKED_CONFLICTED_AUTHORITY'} for r in decision[1:]):failures.append('unapproved decision status')
identity=rows(p/'source_identity_hash_index_candidate_v1.csv')
for r in identity:
 f=Path(r['path'])
 if not f.is_file() or str(f.stat().st_size)!=r['size_bytes'] or hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:failures.append('identity mismatch '+r['source_id'])
clause=rows(p/'four_clause_reassessment_candidate_v1.csv')
if len(clause)!=4 or {r['clause_id'] for r in clause}!={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}:failures.append('clause IDs/count')
if any(r['authority_disposition']!='UNRESOLVED_AUTHORITY' for r in clause):failures.append('clause authority status')
if sum(r['difference_class']=='FORMATTING_ONLY' for r in clause)!=2:failures.append('formatting class count')
full=json.loads((p/'four_clause_full_text_candidate_v1.json').read_text(encoding='utf-8'))
for r in clause:
 d=next(x for x in full['clauses'] if x['clause_id']==r['clause_id'])
 if hashlib.sha256(d['source_text'].encode()).hexdigest()!=r['source_text_sha256'] or hashlib.sha256(d['matrix_text'].encode()).hexdigest()!=r['matrix_text_sha256']:failures.append('clause text hash '+r['clause_id'])
d02=rows(p/'d02_traceability_gaps_candidate_v1.csv');d04=rows(p/'d04_traceability_gaps_candidate_v1.csv');ready=rows(p/'readiness_gate_evidence_candidate_v1.csv')
if len(d02)!=30 or sum(x['item_type']=='TOPIC' for x in d02)!=25 or sum(x['item_type']=='OPEN_ITEM' for x in d02)!=5:failures.append('D02 counts')
if len(d04)!=36 or [sum(x['item_type']==k for x in d04) for k in ['COMPONENT','CONTRACT','INVARIANT']]!=[17,9,10]:failures.append('D04 counts')
if len(ready)!=13 or any(x['status']=='PASS' for x in ready):failures.append('readiness rows/status')
summary={'timestamp':'2026-10-27','prior_manifest_rows':len(prior),'prior_manifest_mismatches':mismatches,'identity_rows':len(identity),'decision_rows':len(decision),'clause_rows':len(clause),'d02_rows':len(d02),'d04_rows':len(d04),'readiness_rows':len(ready),'validation_failures':failures}
(p/'decision_package_validation.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary));sys.exit(1 if failures else 0)
