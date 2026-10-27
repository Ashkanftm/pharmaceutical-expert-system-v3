import csv,zipfile,hashlib,json,re
from pathlib import Path
from xml.etree import ElementTree as ET
root=Path(r'D:\Molecule to Market\V.2')
doc=root/'owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'
mat=root/'06_REPORTS/PA-00B_174_clause_traceability_matrix_v1.6.csv'
out=Path(__file__).parent
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
with zipfile.ZipFile(doc) as z: body=ET.fromstring(z.read('word/document.xml')).find('.//'+W+'body')
p=[]
for n,node in enumerate(list(body),1):
 if node.tag==W+'p':
  s=''.join(t.text or '' for t in node.iter(W+'t'))
  if s:p.append((n,s))
with mat.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
ids={'L01-S01-C04','L01-S01-C05','L02-S10-C04','L03-S10-C05'}
ans=[]
for r in rows:
 if r['Original_Matrix_ID'] not in ids:continue
 cid=r['Original_Matrix_ID']; hits=[(n,s) for n,s in p if cid in s]
 entry={'clause_id':cid,'matrix_text':r['Exact_Source_Wording'],'matrix_text_sha256':hashlib.sha256(r['Exact_Source_Wording'].encode()).hexdigest(),'matrix_locator':r.get('Source_Locator'),'source_occurrences':[]}
 for n,s in hits:
  if s.startswith(cid):
   try: idx=next(i for i,(pn,_) in enumerate(p) if pn==n)
   except StopIteration:continue
   following=[]
   if cid=='L02-S10-C04':
    following=[{'paragraph':pn,'text':txt} for pn,txt in p[idx+1:idx+2]]
    entry['source_occurrences'].append({'heading_paragraph':n,'heading':s,'body':following})
    continue
   if cid=='L03-S10-C05':
    for pn,txt in p[idx+1:]:
     if pn>1320 and txt.startswith('Version '):break
     following.append({'paragraph':pn,'text':txt})
    entry['source_occurrences'].append({'heading_paragraph':n,'heading':s,'body':following})
    continue
   end_by_id={'L01-S01-C04':285,'L01-S01-C05':311}
   for pn,txt in p[idx+1:]:
    if cid in end_by_id and pn>end_by_id[cid]: break
    following.append({'paragraph':pn,'text':txt})
   entry['source_occurrences'].append({'heading_paragraph':n,'heading':s,'body':following})
 ans.append(entry)
result={'document_path':str(doc),'document_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'document_size':doc.stat().st_size,'method':'Extract w:body direct paragraphs; concatenate w:t runs; compare matrix Exact_Source_Wording against heading and following paragraphs through next canonical clause heading. No Unicode normalization in exact comparison.','clauses':ans}
(out/'clause_source_extract.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'doc_hash':result['document_sha256'],'size':result['document_size'],'clauses':[(x['clause_id'],len(x['source_occurrences'])) for x in ans]},ensure_ascii=False))
