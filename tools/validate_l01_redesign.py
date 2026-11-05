#!/usr/bin/env python3
"""Fail-closed design audit for the L01 successor package."""
from pathlib import Path
import csv, re, zipfile, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/'Document/owner files/Master_Project_Documentation_Package_v2.2_OWNER_APPROVED (1)/release/03_Project_Catalog_v1.0_CONTENT_REISSUE.docx'
RED=ROOT/'docs/l01/L01_CLAUSE_SPECIFIC_ARCHITECTURAL_REDESIGN.md'
TRACE=ROOT/'docs/l01/L01_ATOMIC_OBLIGATION_TRACEABILITY.csv'
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def catalog_ids():
    with zipfile.ZipFile(CAT) as z: root=ET.fromstring(z.read('word/document.xml'))
    ps=[''.join(t.text or '' for t in p.findall('.//w:t',NS)).strip() for p in root.findall('.//w:p',NS)]
    return {m.group(1) for x in ps if (m:=re.match(r'^(L01-S\d{2}-C\d{2}) — ',x))}
def main():
    errors=[]; ids=catalog_ids()
    if len(ids)!=89: errors.append(f'Catalog clause count is {len(ids)}, expected 89')
    if not RED.exists() or not TRACE.exists(): errors.append('Required redesign or traceability file missing')
    if TRACE.exists():
        with TRACE.open(encoding='utf8',newline='') as f: rows=list(csv.DictReader(f))
        seen=[r.get('clause_id','') for r in rows]
        if set(seen)!=ids: errors.append(f'Trace clause coverage {len(set(seen))}/89; missing {len(ids-set(seen))}, extra {len(set(seen)-ids)}')
        if len(seen)!=len(set(seen)): errors.append('Duplicate clause-level rows; expected obligation rows with unique IDs')
        if any(r.get('obligation_id')=='PENDING-SEMANTIC-REVIEW' for r in rows): errors.append('Semantic obligation decomposition is pending; no fabricated obligation rows accepted')
        required=['exact_catalog_text','obligation_decomposition','mechanism','typed_contract','state_lifecycle','failure_recovery','acceptance_fixtures','evidence']
        for field in required:
            if any(not r.get(field,'').strip() or 'NOT SPECIFIED' in r.get(field,'') or 'NOT DESIGNED' in r.get(field,'') or 'NOT DECOMPOSED' in r.get(field,'') for r in rows): errors.append(f'{field}: incomplete on one or more obligation records')
        for r in rows:
            if not re.fullmatch(r'A-(?:0[1-9]|1[0-7])',r.get('primary_component','')): errors.append(f'{r.get("clause_id")}: invalid primary component')
    if RED.exists():
        body=RED.read_text(encoding='utf8')
        if not all(x in body for x in ['NOT IMPLEMENTED','NOT VERIFIED','synthetic data','no identifiable patient data']): errors.append('Status or V3 boundary statement missing')
        if len(re.findall(r'^## L01-S\d{2}-C\d{2} ',body,re.M))!=89: errors.append('Redesign does not contain exactly 89 clause sections')
    print(f'Catalog IDs: {len(ids)}; obligation rows: {len(rows) if TRACE.exists() else 0}; design validation: FAIL')
    for e in errors: print('FAIL:',e)
    return 1 if errors else 0
if __name__=='__main__': raise SystemExit(main())
