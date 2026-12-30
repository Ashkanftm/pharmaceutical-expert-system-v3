import csv, json
from pathlib import Path
E=Path('evidence/p2_01')
def load(n):
    with (E/n).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
d=load('P2-28_SOURCE_UNIT_DISPOSITIONS.csv'); a=load('P2-29_OBLIGATION_REALIZATION_CONTRACTS.csv'); c=load('P2-34_DESIGN_VERIFICATION_CASES.csv'); ov=load('P2-28_REVIEWED_DECISION_OVERLAY.csv')
reviewed={x['Source_Unit_ID'] for x in d if x['Decision']=='ROW_REVIEWED_DELEGATED_TECHNICAL_DISPOSITION'}
assert len(reviewed)==193
wave={f'L01-S01-C02-O{i:02d}' for i in range(61,81)}
assert wave <= {x['Source_Unit_ID'] for x in ov}
assert sum(x['Source_Unit_ID'] in wave and x['Scope']=='APPLICABLE' for x in d)==17
assert len(a)==len(c)==732
next_id=next(x['Source_Unit_ID'] for x in d if x['Source_Unit_ID'] not in reviewed)
assert next_id=='L01-S01-C02-O81', next_id
print(json.dumps({'reviewed':len(reviewed),'wave10_overlay':len(wave),'applicable_wave10':17,'atoms':len(a),'cases':len(c),'next':next_id},indent=2))
