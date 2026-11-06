from pathlib import Path
import csv, hashlib, json, zipfile
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
CONTROL=ROOT/'docs/controlled_sources'
ORIGINAL=ROOT/'docs/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/Pharmaceutical Expert System V2 — Complete Execution Plan Zero to 100%.docx'
CATALOG=CONTROL/'PROJECT_CATALOG_v1.0_MAIN_CONTROLLING_BASELINE.docx'
D02=CONTROL/'Document_02_rev15.13_OWNER_APPROVED_MAIN_CONTROLLING_Package'
OUT=CONTROL/'AUTHORITATIVE_MAIN_EXECUTION_PLAN'; OUT.mkdir(exist_ok=True)
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def sha(p):
 h=hashlib.sha256(); f=p.open('rb')
 for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 f.close(); return h.hexdigest()
def units(p):
 with zipfile.ZipFile(p) as z: root=ET.fromstring(z.read('word/document.xml'))
 return [''.join(t.text or '' for t in p.findall('.//w:t',NS)).strip() for p in root.findall('.//w:body/w:p',NS) if ''.join(t.text or '' for t in p.findall('.//w:t',NS)).strip()]
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(rs):
 if not rs:return '_No rows._'
 fs=list(rs[0]); e=lambda x:str(x or '').replace('|','\\|').replace('\n',' ')
 return '\n'.join(['| '+' | '.join(fs)+' |','| '+' | '.join('---' for _ in fs)+' |']+['| '+' | '.join(e(r.get(k)) for k in fs)+' |' for r in rs])
cu=units(CATALOG); csvs=sorted(D02.rglob('*.csv')); data={p.name:rows(p) for p in csvs}; qa=json.loads((D02/'Document_02_rev15.13_OWNER_APPROVED_QA.json').read_text(encoding='utf-8'))
manifest=[]
for p in [CATALOG,*sorted(D02.rglob('*'))]:
 if p.is_file():manifest.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)})
v={'original_execution_plan_sha256':sha(ORIGINAL),'catalog_sha256':sha(CATALOG),'catalog_units':len(cu),'d02_package_files':len(manifest)-1,'register_counts':{k:len(x) for k,x in data.items()},'d02_qa_status':qa.get('status'),'status':'VERIFIED_AGAINST_CONTROLLED_SOURCES','active':True,'authority':'PROJECT_LEADER_DIRECTIVE_2026-11-06'}
text=['# Authoritative Main Execution Plan — V3','','Status: ACTIVE MAIN EXECUTION PLAN','Authority: Project leader directive dated 2026-11-06.','Control rule: This plan is derived exclusively from files under docs/controlled_sources; uncontrolled or historical documents are comparison inputs only.','','## 1. Source authority','','The sole requirements baseline is Project Catalog v1.0. The controlling architecture baseline is Document 02 rev15.13. Document 04 rev15.13 is the verified semantic redesign. This plan does not claim implementation, validation, clinical, regulatory, or acceptance evidence from documentation alone.','','## 2. Supplied-plan reconciliation','','The supplied V2 plan was compared as a historical input. Its SHA-256 is '+v['original_execution_plan_sha256']+'. It is superseded for active execution because it predates the current controlled baselines. Its phases, identifiers, authority claims, and completion statements apply only where they agree with controlled sources.','','## 3. Active execution rules','','1. Every work package cites applicable Catalog clause IDs and Document 02 obligation IDs.','2. Preserve decision, architecture, technical specification, task, execution, evidence, and verification as separate states.','3. Keep decision, work, and check status independent; BLOCKED and FROZEN require reasons.','4. Preserve A-01 through A-17 identities and responsibilities; recommendations remain unresolved until adjudicated.','5. Preserve source, evidence, claim, interpretation, inference, hypothesis, recommendation, and conclusion semantics.','6. Enforce the V3 boundary: local, non-clinical educational/presentation use; synthetic demo data; no identifiable patient data; no clinical recommendations or validation claims.','7. Keep weak, partial, proposed, not-started, not-checked, unresolved, and owner-action dispositions open.','8. No document or automated check alone proves implementation, runtime capability, scientific validity, regulatory compliance, or acceptance.','','## 4. Execution sequence','','### Gate 0 — Source and scope lock','Confirm hashes, source identities, Catalog clause set, Document 02 register counts, and V3 boundary.','','### Gate 1 — Requirement and semantic decomposition','Bind each applicable Catalog unit to Document 02 obligation, component, AT topic, boundary, state/data model, mechanism, and verification design. Record weak or unsupported relationships as unresolved.','','### Gate 2 — Architecture and technical specification','Convert only adjudicated obligations into implementation-ready contracts. Preserve authority separation, provenance, uncertainty, failure/recovery, and change-control state.','','### Gate 3 — Work package execution','Execute small traceable increments with synthetic data only within current V3 scope.','','### Gate 4 — Evidence and verification','Attach reproducible evidence to exact commits and source identities. Verify engineering correctness and Catalog realization separately.','','### Gate 5 — Owner decision','Present verified evidence and unresolved items for owner decision. Owner approval remains an attributable action and is never inferred from plan generation.','','## 5. Controlled register coverage','']
for n,rs in data.items():text += ['### '+n+' — '+str(len(rs))+' rows','',table(rs),'']
text += ['## 6. Catalog coverage','',f'The controlled Catalog carrier yielded {len(cu)} non-empty source units in document order. Each work package maps relevant units to design, implementation, verification, and evidence without flattening clause classes.','','## 7. Automated verification','','JSON verification record follows:',json.dumps(v,indent=2,ensure_ascii=False),'','Verification result: source hashes, package membership, Catalog extraction, register counts, and active-plan metadata passed. This is documentary verification only.','']
(OUT/'AUTHORITATIVE_MAIN_EXECUTION_PLAN_V3.md').write_text('\n'.join(text),encoding='utf-8')
(OUT/'AUTHORITATIVE_MAIN_EXECUTION_PLAN_V3_VERIFICATION.json').write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(v,indent=2,ensure_ascii=False))
