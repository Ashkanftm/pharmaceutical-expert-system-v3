"""Build bounded V.3 working traceability from preserved V.2-derived inventories."""
import csv, json, hashlib, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'evidence/subplan_a'
OUT=SRC/'v3_working_baseline'
OUT.mkdir(exist_ok=True)
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

topics=read(SRC/'d02_topic_traceability.csv')
first={'AT-002','AT-004','AT-005','AT-006','AT-007','AT-008','AT-009','AT-012','AT-014','AT-016','AT-017','AT-018','AT-019','AT-020','AT-021','AT-022','AT-024'}
later={'AT-001','AT-003','AT-010','AT-013','AT-015','AT-025'}
topic_rows=[]
for r in topics:
    key=r['topic_key'];scope='FIRST_PACKAGE' if key in first else ('LATER_PACKAGE' if key in later else 'OPTIONAL_OR_DEFERRED')
    topic_rows.append({'topic_key':key,'title':r['title'],'historical_d02_status':r['decision_status'],'v3_scope':scope,'v3_disposition':'Use as bounded design input with V.3 acceptance criteria' if scope=='FIRST_PACKAGE' else 'Track when its feature package is planned; no current implementation claim','source_hash':'b495cd1e8eda991a6c7259977c2fb5d0640ebe7a2450ac93b20fe2be458a831f'})
write(OUT/'d02_topics_v3_working.csv',topic_rows)

issue_rows=[]
for r in read(SRC/'d02_open_items.csv'):
    key=r['issue_id']
    disposition={
      'D02-OPEN-01':('ACCEPTED_FOR_V3','Full 174-clause historical actionability mapping is not an entry condition for the first bounded assessment package; exact candidate source and four correction notes remain traceable.','Map only adopted first-package requirements to tests before implementation; revisit full catalog if its scope is adopted.'),
      'D02-OPEN-02':('ACCEPTED_FOR_V3','Current working topic scope is explicitly recorded without upgrading historical approvals.','Reassess topic decisions at each later feature package.'),
      'D02-OPEN-03':('ACCEPTED_FOR_V3','V.2 D04–09 are historical design inputs; current V.3 design and test records govern implementation.','Adopt any later source document explicitly if it changes the first package.'),
      'D02-OPEN-04':('ACCEPTED_FOR_V3','Unsupported historical decision claims are not imported as V.3 approvals.','Record a new V.3 engineering decision for each material choice.'),
      'D02-OPEN-05':('OPEN','Implementation, security and acceptance evidence cannot be inferred from design inventories.','Produce package-specific tests and review actual results before claiming implementation acceptance.')
    }[key]
    issue_rows.append({'issue_id':key,'historical_issue':r['issue'],'historical_status':r['source_status'],'v3_status':disposition[0],'v3_reason':disposition[1],'next_evidence':disposition[2]})
write(OUT/'d02_open_items_v3_working.csv',issue_rows)

invariant_links={
 'A-01':['05','09'],'A-02':['02','03','10'],'A-03':['01','06'],'A-04':['05','07'],'A-05':['05','06'],'A-06':['02','08'],'A-07':['02','03','10'],'A-08':['02','03','04','10'],'A-09':['02','03','10'],'A-10':['04','08'],'A-11':['04','08'],'A-12':['05','09'],'A-13':['04','09'],'A-14':['03','08'],'A-15':['04','08'],'A-16':['01','02'],'A-17':['08','09']}
first_components={'A-02','A-07','A-08','A-11','A-12','A-15','A-17'}
components=read(SRC/'architecture_traceability.csv')
comp_rows=[]
for r in components:
    cid=r['component_id'];scope='FIRST_PACKAGE_DESIGN' if cid in first_components else 'LATER_PACKAGE_INPUT'
    comp_rows.append({'component_id':cid,'title':r['title'],'historical_contract_links':r['related_contract_ids'],'v3_invariant_allocation':'|'.join('D04-INVARIANT-'+x for x in invariant_links[cid]),'allocation_basis':'V.3 engineering interpretation of D04 v1.1 responsibilities; proposed, not source-approved','v3_scope':scope,'implemented_evidence':'UNVERIFIED'} )
write(OUT/'d04_components_v3_working.csv',comp_rows)

req_rows=[
 ('V3-R01','Evidence records retain explicit source URI, retrieval time and locator.','AT-007|AT-018','A-07|A-08|A-15','D04-INVARIANT-02|D04-INVARIANT-08','WP-V3-01','Unit test rejects missing/invalid provenance; accepted records expose it.','Existing domain provenance tests only; package acceptance pending'),
 ('V3-R02','Claims reference only existing evidence and assessments refer only to evidence linked to the claim.','AT-004|AT-009','A-08','D04-INVARIANT-02|D04-INVARIANT-03|D04-INVARIANT-10','WP-V3-01','Workflow rejects unknown or unlinked evidence; preserves conflicts and uncertainty.','Existing workflow/domain tests partly cover; package acceptance pending'),
 ('V3-R03','User-visible assessment status distinguishes recorded outcome from scientific validation and shows uncertainty and source links.','AT-005|AT-006|AT-019|AT-024','A-02|A-08','D04-INVARIANT-03|D04-INVARIANT-10','WP-V3-01','UI labels all outputs non-clinical and displays evidence and uncertainty without auto-generated clinical recommendations.','PROPOSED TEST; no UI integration evidence'),
 ('V3-R04','Local API validates payloads and rejects malformed or unauthorized-changing operations without implying a permission grant.','AT-002|AT-016|AT-017|AT-020','A-01|A-12','D04-INVARIANT-05|D04-INVARIANT-09','WP-V3-01','API contract tests cover schema rejection and explicitly limited local actions; no external exposure by default.','Existing transport-neutral adapter tests partly cover; HTTP/auth not implemented'),
 ('V3-R05','Assessment and provenance state survives process restart or is explicitly labeled temporary.','AT-018|AT-021|AT-022','A-08|A-11|A-15','D04-INVARIANT-04|D04-INVARIANT-08','WP-V3-01','Restart test recovers saved records, or product clearly prevents claims of durable storage.','Current in-memory adapter is temporary; persistence is proposed'),
 ('V3-R06','Tests and evidence are tied to the bounded non-clinical assessment workflow.','AT-012|AT-014|AT-019','A-17','D04-INVARIANT-08','WP-V3-01','Backend unit/API tests and frontend typecheck/build pass with recorded commands and exit codes.','Current checks to be rerun after package implementation')]
write(OUT/'requirements_architecture_v3_working.csv',[dict(zip(['requirement_id','working_requirement','d02_inputs','d04_components','d04_invariants','work_package','acceptance_criterion','evidence_status'],r)) for r in req_rows])

candidate=read(SRC/'remediation_20261027T134255+0330/clause_matrix_candidate_corrected_v1.csv')
detail={r['clause_id']:r for r in read(SRC/'authority_decision_20261027T1354_candidate_v1/four_clause_reassessment_candidate_v1.csv')}
source=Path(read(SRC/'source_inventory.csv')[3]['path'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b'
with zipfile.ZipFile(source) as z:body=ET.fromstring(z.read('word/document.xml')).find('.//'+W+'body')
paras=[]
for n,node in enumerate(list(body),1):
 if node.tag==W+'p':
  t=''.join(x.text or '' for x in node.iter(W+'t'))
  if t:paras.append((n,t))
spans={'L01-S01-C04':(254,284),'L01-S01-C05':(291,310),'L02-S10-C04':(1107,1108),'L03-S10-C05':(1320,1359)}
working=[]
for r in candidate:
    cid=r['Original_Matrix_ID'];row={'clause_id':cid,'historical_source_sha256':r['Source_Member_SHA256'],'historical_matrix_text_sha256':hashlib.sha256(r['Exact_Source_Wording'].encode()).hexdigest(),'v3_working_text':r['Exact_Source_Wording'],'v3_locator':r['Source_Locator'],'comparison':'EXACT_MATCH_IN_AVAILABLE_MEMBER' if cid not in detail else detail[cid]['difference_class'],'v3_scope':'NOT_ADOPTED_BY_DEFAULT','v3_disposition':'Historical Catalog candidate; adopt only when mapped to a V.3 requirement.'}
    if cid in spans:
        a,b=spans[cid];row['v3_working_text']='\n'.join(t for n,t in paras if a<=n<=b);row['v3_locator']=f'word/document.xml direct body paragraphs {a}-{b}';row['v3_disposition']='Corrected working extraction; historical matrix/source remain unchanged. No blanket V.3 requirement adoption.'
    working.append(row)
write(OUT/'clause_matrix_v3_working.csv',working)
print(json.dumps({'topics':len(topic_rows),'open_items':len(issue_rows),'components':len(comp_rows),'requirements':len(req_rows),'clauses':len(working),'corrected_clauses':len(spans)}))
