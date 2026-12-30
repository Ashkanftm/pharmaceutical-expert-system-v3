import csv, pathlib
root=pathlib.Path('.')
e=root/'evidence/p2_01'
with (e/'P2-28_SOURCE_UNIT_DISPOSITIONS.csv').open(encoding='utf-8-sig',newline='') as f: disp={r['Source_Unit_ID']:r for r in csv.DictReader(f)}
with (e/'P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv').open(encoding='utf-8-sig',newline='') as f: atoms={r['Source_Unit_ID']:r for r in csv.DictReader(f) if r['Source_Unit_ID'].startswith('L01-S01-C06-O')}
with (e/'P2-34_DESIGN_VERIFICATION_CASES.csv').open(encoding='utf-8-sig',newline='') as f: cases={r['Atomic_Obligation_ID']:r for r in csv.DictReader(f) if r['Atomic_Obligation_ID'].startswith('L01-S01-C06-O')}
text=(e/'PHASE2_STAGE1_OWNER_DIRECTED_BATCH_2026-12-03.md').read_text(encoding='utf-8-sig')
records=[]
for n in range(46,66):
 sid=f'L01-S01-C06-O{n:02d}'
 i=text.index('| '+sid+' |')
 line=text[i:text.index('\n',i)].strip().strip('|')
 cols=[x.strip() for x in line.split('|')]
 if len(cols)<4: raise ValueError((sid,cols))
 disposition, design, status=cols[1],cols[2],cols[3]
 trace=n in (48,49); blocked=n in (46,47)
 if n in (59,60,62,63,64,65): disposition='Applicable: '+disp[f'L01-S01-C06-O{n:02d}']['Source_Text'].strip().rstrip(';')+'.'
 if trace:
  oracle='TRACE_ONLY source heading/context; retain parent-child lineage, create no independent behavior, atom, contract, or verification case.'
  boundary='Any generated atomic obligation or case for this heading is a failure; preserve the exact heading and lineage only.'
  state='TRACE_ONLY'; dependency='No atom/case; child operative source units carry obligations.'
 else:
  oracle=design
  boundary='Use deterministic synthetic local educational fixtures only; no identifiable patient data, clinical recommendation/validation, external governance workflow, physical/industrial execution, or unsupported capability claim. Missing required evidence must fail closed with no forbidden mutation.'
  if blocked:
   oracle += ' Inventory-wide oracle: require verified authoritative 92-domain artifact identity, version, SHA-256, and exactly 92 unique entries; while absent return BLOCKED/NEEDS_REVIEW and do not fabricate domain entries or mappings.'
   boundary += ' If authoritative artifact identity/hash/count/uniqueness is absent or invalid, status remains BLOCKED/NEEDS_REVIEW.'
   state='BLOCKED'; dependency='Verified authoritative 92-domain registry artifact identity/version/hash and 92 unique entries; absent.'
  else:
   state='DESIGN_SPECIFIED'; dependency=status
 atom=atoms.get(sid); case=cases.get(sid)
 if not trace and not blocked and (disp[sid]['Scope']=='TRACE_ONLY' or not atom or not case):
  state='BLOCKED'; dependency='Existing exact same-ID contract/case linkage absent; create linked design evidence only from the source-specific oracle.'
  oracle += ' Missing exact same-ID contract/case linkage is a measurable evidence gap; return BLOCKED/NEEDS_REVIEW.'
 records.append({'Source_Unit_ID':sid,'Exact_Source_Reference':disp[sid]['Source_Text'],'Disposition_Scope':('CONTEXT_RATIONALE/TRACE_ONLY' if trace else 'OBLIGATION/APPLICABLE'),'Disposition_Rationale':disposition,'Source_Specific_Oracle':oracle,'Boundary_Failure_Criterion':boundary,'Linked_Contract_ID':'' if trace else sid,'Linked_Case_ID':'' if trace else (case or {}).get('Verification_Case_ID',f'P2-DV-{sid}'),'Dependency_Blocker':dependency,'Status':state})
fields=list(records[0])
with (e/'P2-28_SOURCE_SPECIFIC_ORACLE_REGISTER.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(records)
