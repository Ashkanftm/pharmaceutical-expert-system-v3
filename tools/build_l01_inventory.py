from pathlib import Path
import csv,re,zipfile,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]; ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def paras(p):
 with zipfile.ZipFile(p) as z: x=ET.fromstring(z.read('word/document.xml'))
 return [''.join(t.text or '' for t in q.findall('.//w:t',ns)).strip() for q in x.findall('.//w:p',ns)]
p=paras(R/'Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'); hs=[]
for i,x in enumerate(p):
 m=re.match(r'^(L01-S\d{2}-C\d{2}) — (.*)$',x)
 if m: hs.append((i,m.group(1),m.group(2)))
C={}
for n,(i,cid,title) in enumerate(hs):
 end=hs[n+1][0] if n+1<len(hs) else len(p); b=[]
 for x in p[i+1:end]:
  if x.startswith('L01-S') and ' — ' in x: break
  if x and not x.startswith(('Transfer status:','Change-control note:')): b.append(x)
 if b and cid not in C:C[cid]=(title,'\n'.join(b).strip())
assert len(C)==89,len(C)
inv=(R/'docs/source_inputs/l01/L01_89_Clause_Complete_Source_and_Architecture_Inventory_EXTRACTED.md').read_text(encoding='utf8'); rows=[]
for x in inv.splitlines():
 if re.match(r'^\d+,L01-',x):
  try: rows.append(next(csv.reader([x])))
  except csv.Error: pass
assert len(rows)==89,len(rows)
o=R/'docs/l01';o.mkdir(exist_ok=True); lines=['# L01 clause-specific architectural redesign','','**Status:** BLOCKED DESIGN CANDIDATE. Implementation NOT IMPLEMENTED; runtime NOT VERIFIED.','','**Controlling requirements baseline:** V2 Project Catalog v1.0. Exact repository carrier: `Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx`; SHA-256 `87263ec252dc1c39c58126ba416b793404e47cf2e9ac698bc4e70e6e93b0b68b`. Catalog v0.9 is not used or claimed equivalent.','','**Reconciliation:** Exact wording is extracted from the source DOCX. The prior draft failed semantic decomposition and mechanism specificity. Automated sentence splitting cannot establish independent obligations; arbitrary counts or generic mechanism rows would repeat that failure. Each clause is retained for editorial decomposition. No design PASS is claimed.','']
with (o/'L01_ATOMIC_OBLIGATION_TRACEABILITY.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f); w.writerow(['obligation_id','clause_id','exact_catalog_text','obligation_decomposition','mechanism','primary_component','supporting_components','AT_refs_verified','typed_contract','state_lifecycle','failure_recovery','boundary','acceptance_fixtures','evidence','implementation_status','runtime_status'])
 for row in rows:
  cid=row[1];title,body=C[cid]; w.writerow(['PENDING-SEMANTIC-REVIEW',cid,body,'NOT DECOMPOSED','NOT DESIGNED','UNASSIGNED','','','NOT SPECIFIED','NOT SPECIFIED','NOT SPECIFIED','V3 boundary applies; clause review pending','NOT SPECIFIED','NOT SPECIFIED','NOT IMPLEMENTED','NOT VERIFIED'])
  lines += [f'## {cid} — {title}','','**Exact Catalog v1.0 wording**','', '> '+body.replace('\n','\n> '),'','**Design disposition:** clause-specific obligation decomposition, mechanism, typed payload, lifecycle, failure/recovery, acceptance fixtures and evidence remain pending. Inherited component and AT mappings have not been validated.','','- AT names/content must be verified against Document 02 rev15.11 before use.','- D04 relationship: component/contract context only; successor contracts are not retroactively approved D04 contracts.','- V3 boundary: local non-clinical educational/presentation use; synthetic data; no identifiable patient data, clinical recommendations/validation claims, or external legal/licensing/authority/governance workflows.','- Status: NOT IMPLEMENTED / NOT VERIFIED.','']
(o/'L01_CLAUSE_SPECIFIC_ARCHITECTURAL_REDESIGN.md').write_text('\n'.join(lines),encoding='utf8')
