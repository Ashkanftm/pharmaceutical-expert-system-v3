import csv, zipfile, re, unicodedata, hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
base=Path(r'D:\Molecule to Market\V.2')
doc=base/'owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'
matrix=base/'06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.6.csv'
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
with zipfile.ZipFile(doc) as z: root=ET.fromstring(z.read('word/document.xml'))
body=root.find('.//'+W+'body')
paras=[]
for i,node in enumerate(list(body),1):
 if node.tag==W+'p':
  txt=''.join(t.text or '' for t in node.iter(W+'t'))
  if txt: paras.append((i,txt))
with matrix.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
targets={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}
for r in rows:
 if r['Original_Matrix_ID'] not in targets: continue
 cid=r['Original_Matrix_ID']; print('\n###',cid,'MATRIX_SHA256',hashlib.sha256(r['Exact_Source_Wording'].encode()).hexdigest())
 print('MATRIX_LOCATOR',r.get('Source_Locator',''))
 # show canonical ID mentions and associated nearby body paragraph records
 positions=[j for j,(n,t) in enumerate(paras) if cid in t]
 print('ID_MENTIONS',[(paras[j][0],paras[j][1][:300]) for j in positions])
 for j in positions[-3:]:
  print('CONTEXT')
  for n,t in paras[max(0,j-1):min(len(paras),j+8)]: print(n,repr(t[:1200]))
 print('MATRIX_TEXT',repr(r['Exact_Source_Wording']))
print('DOC_SHA256',hashlib.sha256(doc.read_bytes()).hexdigest(),'SIZE',doc.stat().st_size)
