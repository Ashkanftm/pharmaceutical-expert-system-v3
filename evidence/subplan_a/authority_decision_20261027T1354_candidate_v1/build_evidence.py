import csv, hashlib, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
OLD=ROOT/'evidence/subplan_a/remediation_20261027T134255+0330'
V2=ROOT.parent/'V.2'
REL=V2/'owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release'
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,rows):
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def read(name):
 with (OLD/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
source=read('source_inventory.csv')
extra=[('owner_archive_disposition_2026_10_27',V2/'06_REPORTS/PA-PhaseA-Closeout_2026-10-26/PhaseA_Owner_Disposition_Successor_2026-10-27.md','Owner direction selecting archive 584 for active V.2 documentation; no gate decision'),('roadmap_v1_7_approval',V2/'00_GOVERNANCE/source_controls/Roadmap_v1.7_Exact_Baseline_Approval_Record_v1.0.md','Exact Roadmap approval within documentary scope'),('s0g0_bounded_decision',V2/'06_REPORTS/PA-00B_S0G0_Final_Disposition_v1.0.md','Bounded historical S0-G0 PASS/EXIT claim'),('g0_prior_pass_claim',V2/'06_REPORTS/PA-00B-013_G0_Decision_v1.0.md','Historical bounded documentary PASS claim under archive 090'),('g0_later_assessment',V2/'06_REPORTS/PA-00B-016_Gate_Assessment_v3.0.md','Later documentary assessment recommends G0 HOLD; no new decision'),('roadmap_v1_7',V2/'00_GOVERNANCE/roadmap/DOC-05_Project_Roadmap_v1.7_OWNER_APPROVED_CURRENT.docx','Roadmap v1.7 approved exact bytes under APR-DOC05-2026-10-23-02')]
identity=[]
for row in source:
 p=Path(row['path']);identity.append({'source_id':row['source_id'],'path':str(p),'size_bytes':p.stat().st_size if p.is_file() else '', 'sha256':digest(p) if p.is_file() else '', 'status':'FOUND_BYTES_VERIFIED' if p.is_file() else 'NOT_FOUND','approval_scope_note':'Identity from previous bound inventory; authority assessed separately'})
for sid,p,note in extra:identity.append({'source_id':sid,'path':str(p),'size_bytes':p.stat().st_size if p.is_file() else '', 'sha256':digest(p) if p.is_file() else '', 'status':'FOUND_BYTES_VERIFIED' if p.is_file() else 'NOT_FOUND','approval_scope_note':note})
write('source_identity_hash_index_candidate_v1.csv',identity)
with zipfile.ZipFile(REL/'03_Project_Catalog_v1.0_CONTENT_REISSUE.docx') as z:body=ET.fromstring(z.read('word/document.xml')).find('.//'+W+'body')
paragraphs=[]
for n,node in enumerate(list(body),1):
 if node.tag==W+'p':
  t=''.join(x.text or '' for x in node.iter(W+'t'))
  if t:paragraphs.append((n,t))
with (V2/'06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.6.csv').open(encoding='utf-8-sig',newline='') as f:matrix={x['Original_Matrix_ID']:x for x in csv.DictReader(f)}
spans={'L01-S01-C04':(254,284),'L01-S01-C05':(291,310),'L02-S10-C04':(1107,1108),'L03-S10-C05':(1320,1359)}
clause=[]; details=[]
for cid,(start,end) in spans.items():
 source_lines=[t for n,t in paragraphs if start<=n<=end];source_text='\n'.join(source_lines);old=matrix[cid]['Exact_Source_Wording'];old_lf=old.replace('\r\n','\n');source_no_blank='\n'.join(s for s in old_lf.split('\n') if s)
 located=[n for n,t in paragraphs if t.startswith(cid)]
 kind='FORMATTING_ONLY' if source_no_blank==source_text else 'SUBSTANTIVE_OR_SCOPE_DIFFERENCE'
 if cid=='L02-S10-C04':kind='SCOPE_CONTAMINATION_L03_SECTION'
 if cid=='L03-S10-C05':kind='SCOPE_CONTAMINATION_VERSION_NOTES'
 clause.append({'clause_id':cid,'document_sha256':digest(REL/'03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'),'matrix_text_sha256':hashlib.sha256(old.encode()).hexdigest(),'source_text_sha256':hashlib.sha256(source_text.encode()).hexdigest(),'exact_match':str(old==source_text).upper(),'line_ending_and_blank_line_normalized_match':str(source_no_blank==source_text).upper(),'difference_class':kind,'source_paragraph_span':f'{start}-{end}','id_occurrence_paragraphs':';'.join(map(str,located)),'old_matrix_locator':matrix[cid]['Source_Locator'],'authority_disposition':'UNRESOLVED_AUTHORITY','next_action':'Decide controlling Catalog member and occurrence policy; then approve bounded matrix correction if supported.'})
 details.append({'clause_id':cid,'source_paragraph_span':f'{start}-{end}','source_text':source_text,'matrix_text':old})
write('four_clause_reassessment_candidate_v1.csv',clause)
(OUT/'four_clause_full_text_candidate_v1.json').write_text(json.dumps({'method':'Direct w:body paragraph index, concatenated w:t text. Exact comparison of Unicode strings; secondary comparison converts CRLF to LF and removes empty matrix lines. This does not grant authority.','source_document':str(REL/'03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'),'source_sha256':digest(REL/'03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'),'clauses':details},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
topics=read('d02_topic_coverage_candidate_v1.csv'); opens=read('d02_open_items_candidate_v1.csv');components=read('d04_component_traceability_candidate_v1.csv');contracts=read('d04_contract_traceability_candidate_v1.csv');invariants=read('d04_invariant_traceability_candidate_v1.csv')
d02=[]
for r in topics:d02.append({'item_id':r['topic_key'],'item_type':'TOPIC','available_source':'D02 rev15.7 table 5','evidence_found':r['title'],'gap':'Approval/decision and downstream traceability not established for requested rev15.8','status':'PARTIALLY_VERIFIED','closure':'Obtain rev15.8 or competent disposition; assess topic-level decisions and links.'})
for r in opens:d02.append({'item_id':r['issue_id'],'item_type':'OPEN_ITEM','available_source':'D02 rev15.7 table 7','evidence_found':r['issue'],'gap':r['closure_condition'],'status':'OPEN','closure':'Satisfy source closure condition with attributable evidence and competent disposition.'})
write('d02_traceability_gaps_candidate_v1.csv',d02)
d04=[]
for r in components:d04.append({'item_id':r['component_id'],'item_type':'COMPONENT','available_source':'D04 v1.1 tables 3,7,8','supported_link':r['related_contract_ids'],'unsupported_or_missing':'All ten invariants are architecture-wide; component allocation unverified. Requirement->work package->test->evidence chain absent.','status':'PARTIALLY_VERIFIED','closure':'Confirm controlling D04 version; record source-backed component allocations, requirements, work packages, acceptance tests and evidence.'})
for r in contracts:d04.append({'item_id':r['contract_id'],'item_type':'CONTRACT','available_source':'D04 v1.1 table 8','supported_link':r['primary_components'],'unsupported_or_missing':'Normative contract inventory; implementation/test/evidence unverified','status':'PARTIALLY_VERIFIED','closure':'Bind source version and acceptance/test/evidence links.'})
for r in invariants:d04.append({'item_id':r['invariant_id'],'item_type':'INVARIANT','available_source':'D04 v1.1 table 3','supported_link':'Architecture-wide driver/consequence','unsupported_or_missing':'No source-backed per-component allocation or test/evidence coverage','status':'PARTIALLY_VERIFIED','closure':'Obtain competent allocation and traceable acceptance/evidence.'})
write('d04_traceability_gaps_candidate_v1.csv',d04)
print(json.dumps({'sources':len(identity),'clauses':len(clause),'clause_kinds':{r['clause_id']:r['difference_class'] for r in clause},'d02_rows':len(d02),'d04_rows':len(d04)}))
