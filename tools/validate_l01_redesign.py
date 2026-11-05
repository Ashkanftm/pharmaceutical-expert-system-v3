import json,pathlib,sys
root=pathlib.Path(__file__).resolve().parents[1]; obs=json.loads((root/'docs/l01/L01_atomic_obligation_register.json').read_text(encoding='utf-8'))['obligations']; errors=[]
clauses={o['source_clause_id'] for o in obs}; ids=[o['obligation_id'] for o in obs]
if len(clauses)!=89: errors.append(f'clause coverage {len(clauses)}/89')
if len(ids)!=len(set(ids)): errors.append('duplicate obligation IDs')
valid={f'A-{i:02d}' for i in range(1,18)}; required=['behavior_decision_logic','primary_component','contract_ref','typed_inputs','typed_outputs','invariants','state_model','failure_recovery','acceptance_criteria','evidence_artifacts','source_span']
for o in obs:
 for k in required:
  if not str(o.get(k,'')).strip(): errors.append(f"{o['obligation_id']} empty {k}")
 if o['primary_component'] not in valid or any(x not in valid for x in o['supporting_components']): errors.append(f"{o['obligation_id']} invalid component")
 if o['implementation_status']!='NOT IMPLEMENTED' or o['runtime_verification_status']!='NOT VERIFIED': errors.append(f"{o['obligation_id']} status inflation")
 if not o['obligation_id'].startswith(o['source_clause_id']+'-O'): errors.append(f"{o['obligation_id']} reverse traceability")
print(json.dumps({'status':'PASS' if not errors else 'FAIL','clauses':len(clauses),'obligations':len(obs),'errors':errors},indent=2)); sys.exit(1 if errors else 0)
