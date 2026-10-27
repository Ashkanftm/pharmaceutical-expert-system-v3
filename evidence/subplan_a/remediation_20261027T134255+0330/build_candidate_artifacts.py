import csv, json, hashlib, shutil
from pathlib import Path
from difflib import SequenceMatcher
base=Path(__file__).parent; parent=base.parent
manifest=parent/'source_inventory.csv'; compare=parent/'clause_text_comparison.csv'; topics=parent/'d02_topic_traceability.csv'; opens=parent/'d02_open_items.csv'; arch=parent/'architecture_traceability.csv'; contracts=parent/'d04_contract_traceability.csv'; invariants=parent/'d04_invariant_traceability.csv'
for src,dst in [(manifest,'source_authority_lineage_register_candidate_v1.csv'),(topics,'d02_topic_coverage_candidate_v1.csv'),(arch,'d04_component_traceability_candidate_v1.csv'),(contracts,'d04_contract_traceability_candidate_v1.csv'),(invariants,'d04_invariant_traceability_candidate_v1.csv')]:shutil.copyfile(src,base/dst)
extract=json.loads((base/'clause_source_extract.json').read_text(encoding='utf-8'))
with (Path(r'D:\Molecule to Market\V.2')/'06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.6.csv').open(encoding='utf-8-sig',newline='') as f: source_rows=list(csv.DictReader(f)); fields=list(source_rows[0])
ids={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}
for r in source_rows:
 if r['Original_Matrix_ID'] in ids:
  data=next(x for x in extract['clauses'] if x['clause_id']==r['Original_Matrix_ID'])
  texts=[]
  for occ in data['source_occurrences']:
   texts.append('\n'.join([occ['heading']]+[p['text'] for p in occ['body']]))
  canonical=texts[-1] if texts else ''
  r['Remediation_Candidate_Wording']=canonical
  r['Remediation_Source_SHA256']=extract['document_sha256']
  last_body=data['source_occurrences'][-1]['body'] if texts else []
  end_para=last_body[-1]['paragraph'] if last_body else data['source_occurrences'][-1]['heading_paragraph']
  r['Remediation_Source_Locator']='word/document.xml paragraphs '+str(data['source_occurrences'][-1]['heading_paragraph'])+'-'+str(end_para) if texts else ''
  r['Remediation_Comparison']='UNRESOLVED_AUTHORITY'
  r['Remediation_Disposition']='Candidate source text captured; do not replace original until source authority and occurrence selection are approved.'
  old=r['Exact_Source_Wording']; ratio=SequenceMatcher(None,old,canonical).ratio(); r['Remediation_Similarity']=f'{ratio:.6f}'
  # Longest differing spans, for review only
  matcher=SequenceMatcher(None,old,canonical); changes=[]
  for tag,i1,i2,j1,j2 in matcher.get_opcodes():
   if tag!='equal':changes.append({'kind':tag,'matrix':old[i1:i2],'candidate':canonical[j1:j2]})
  (base/(r['Original_Matrix_ID']+'_diff.json')).write_text(json.dumps({'clause_id':r['Original_Matrix_ID'],'matrix':old,'candidate':canonical,'source_occurrences':data['source_occurrences'],'changes':changes},ensure_ascii=False,indent=2),encoding='utf-8')
newfields=fields+['Remediation_Candidate_Wording','Remediation_Source_SHA256','Remediation_Source_Locator','Remediation_Comparison','Remediation_Disposition','Remediation_Similarity']
with (base/'clause_matrix_candidate_corrected_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=newfields,lineterminator='\n'); w.writeheader(); w.writerows(source_rows)
with (base/'clause_discrepancy_report_candidate_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['clause_id','matrix_locator','matrix_text_sha256','source_sha256','source_locator','candidate_occurrences','character_diff_ratio','disposition','differences_file'],lineterminator='\n'); w.writeheader()
 for cid in sorted(ids):
  row=next(r for r in source_rows if r['Original_Matrix_ID']==cid); dat=next(x for x in extract['clauses'] if x['clause_id']==cid)
  w.writerow({'clause_id':cid,'matrix_locator':row.get('Source_Locator',''),'matrix_text_sha256':hashlib.sha256(row['Exact_Source_Wording'].encode()).hexdigest(),'source_sha256':extract['document_sha256'],'source_locator':row.get('Remediation_Source_Locator',''),'candidate_occurrences':len(dat['source_occurrences']),'character_diff_ratio':row.get('Remediation_Similarity',''),'disposition':'UNRESOLVED_AUTHORITY; candidate text only','differences_file':cid+'_diff.json'})
with opens.open(encoding='utf-8-sig',newline='') as f: oldopen=list(csv.DictReader(f))
with (base/'d02_open_items_candidate_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cols=list(oldopen[0])+['source_wording','source_locator','required_decision_or_evidence','supported_downstream_links','closure_status','next_action']; w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader()
 for row in oldopen:
  row.update({'source_wording':row['issue'],'source_locator':'D02 rev15.7 Table 7 (paragraph locator not reconstructed in this candidate)','required_decision_or_evidence':row['closure_condition'],'supported_downstream_links':'Only prior matrix pointers; no acceptance-test/evidence links established here','closure_status':'OPEN / UNVERIFIED','next_action':'Obtain controlling D02 rev15.8 or competent source-authority disposition; then satisfy stated closure condition.'});w.writerow(row)
readiness=[
('GAP-07','Dataset identity, rights/provenance, purpose, classification/access, retention and representativeness before use','No dataset or dataset-rights package identified in V.3 evidence reviewed','Existing V.2 assessment states none used; no dataset hash/rights evidence','BLOCKED','Provide owner-selected dataset package and rights evidence; competent disposition before use.'),
('PA-00C','Entry prerequisites and explicit authority','V.2 closure note and entry records; states NOT AUTHORIZED TO START / G0 HOLD','Read documentary records; no current entry authority for V.3 task established','BLOCKED','Resolve source authority and prerequisite gates; obtain explicit entry authority.'),
('PA-00D','Exact Roadmap text, phase scope, competent authority and accepted controls','V.2 PA-00D risks/dependencies/work packages; R-01/D-01 open','Inspected row-level register; exact controlling Roadmap clause extraction and competent disposition absent','BLOCKED','Bind exact Roadmap v1.7 clauses and obtain attributable competent phase decision.'),
('PA-01','Controlling execution-plan and closure criteria','No PA-01 authoritative decision record located in focused records searched','Filename search in V.2; plan v2.1 absent from prior source search','UNVERIFIED','Supply controlling plan and PA-01 decision/evidence requirements.'),
('WP-00','Authorized immutable candidate and runtime/dependency/test baseline','V.3 scaffold; no Git HEAD, all files untracked','Git status and interpreter/tool checks; project test suite can run with configured import path','PARTIALLY VERIFIED','Establish authorized source baseline and accepted environment manifest after gate prerequisites.'),
('S0-G0','Criterion-level disposition preceding G0','V.2 final bounded disposition v3.0 records PASS/EXIT for personal local non-clinical scope','Read disposition and v3 criterion matrix; source authority conflicts explicitly residual','VERIFIED_BOUNDED_PRIOR_DECISION','Reconfirm applicability to current task scope; it is bounded and does not authorize implementation.'),
('G0','Separate documentary baseline readiness after S0-G0','V.2 PA-00B-013 claims PASS; PA-00B-016 latest source-authority request says conflict unresolved/G0 HOLD','Conflicting records and authority dispute reviewed; current task cannot issue competent superseding decision','BLOCKED','Competent authority reconcile archive/approval conflict and bind controlling source versions; make current criterion-level G0 decision.'),
('Document 07/08','Applicability/current controlled versions','D07/D08 v1.1 in exact active archive member list; not standalone V.3 source holdings','Read-only archive inventory and existing SHA-256 manifest; package approval scope not member-level approval','FOUND_AUTHORITY_LIMITED','Bind versions as candidate inputs; establish member-level status/applicability before normative use.') ]
with (base/'readiness_evidence_assessment_candidate_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cols=['item','acceptance_criterion','evidence_located','verification_method_result','status','next_closure_action'];w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader();[w.writerow(dict(zip(cols,r))) for r in readiness]
print('candidate artifacts written; clause rows',len(source_rows),'changed original IDs',sum(r['Original_Matrix_ID'] in ids for r in source_rows),'topics',sum(1 for _ in csv.DictReader(topics.open(encoding='utf-8-sig'))),'components',sum(1 for _ in csv.DictReader(arch.open(encoding='utf-8-sig'))))
