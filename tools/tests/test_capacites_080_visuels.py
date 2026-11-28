#!/usr/bin/env python3
"""Empêche les intégrations visuelles de modifier les mécaniques de base.
Le hash est celui de la fiche d'origine hors champs cosmétiques.
"""
import copy, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'docs/integration-080-lot-visuel.json').read_text(encoding='utf-8'))
keys={'HitboxAction':['PreActions','ActionFX','Emitter','TileEmitter'], 'Data':['IntroFX','HitFX'], 'Explosion':['IntroFX','ExplodeFX','Emitter','TileEmitter']}
def neutral(x):
    x=copy.deepcopy(x)
    for section,fields in keys.items():
        for field in fields:x[section].pop(field,None)
    return x
def digest(o):return hashlib.sha256(json.dumps(neutral(o),sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def nodes(x):
    if isinstance(x,dict):
        for k,v in x.items():
            if k=='AnimIndex' and isinstance(v,str):yield v
            yield from nodes(v)
    elif isinstance(x,list):
        for v in x:yield from nodes(v)
assert len(manifest)==26 and len({x['id'] for x in manifest})==26
for row in manifest:
    p=ROOT/'base/Data/Skill'/f"{row['id']}.json"
    o=json.loads(p.read_text(encoding='utf-8-sig'))['Object']
    assert digest(o)==row['empreinte_mecanique_sha256'],row['id']
    refs=set(nodes(o))
    for path in row['banques']:
        p=ROOT/path
        assert p.is_file() and p.stat().st_size>0,path
        assert p.stem in refs,path
print('OK : 26 fiches, mécaniques natives conservées et banques présentes. Aucun test en jeu ici.')
