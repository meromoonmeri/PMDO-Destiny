#!/usr/bin/env python3
"""Vérifie la table Z, les références et les identifiants des cristaux réservés."""
from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[2]
def obj(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))['Object']
regles=json.loads((R/'docs/regles-capacites-z-080.json').read_text(encoding='utf8'))
manifest=json.loads((R/'docs/manifest-capacites-z-080.json').read_text(encoding='utf8'))
assert len(regles)==35 and {r['id'] for r in regles}=={r['id'] for r in manifest['fiches']}
assert len({r['crystal'] for r in regles})==35
assert sum(r['kind']=='generic' for r in regles)==18
assert sum(r['kind']=='signature' for r in regles)==17
source=(R/'base/Data/Script/destiny/z_regles_080.lua').read_text(encoding='utf8')
for r in regles:
 assert 'id="'+r['id']+'"' in source and 'cristal="'+r['crystal']+'"' in source
 assert obj('base/Data/Skill/'+r['id']+'.json')['Data']['Element']==r['element'],r['id']
 if r['kind']=='signature':
  assert (R/'base/Data/Skill'/(r['base']+'.json')).is_file(),r['base']
  assert r['species_forms'] or r.get('blocked_reason'),r['id']
  for sp,forms in r['species_forms'].items():
   monster=obj('base/Data/Monster/'+sp+'.json');assert all(0<=i<len(monster['Forms']) for i in forms),(sp,forms)
 else:assert r['crystal']=='held_z_'+r['element']
assert 'skill.Charges<=0' in source and 'skill.Sealed' in source and 'ch.Dead' in source
assert 'category==1 or category==2' in source and 'regle.blocage' in source
print('OK : 18 règles Z génériques, 17 signatures et références ; activation et acquisition non fournies.')
