#!/usr/bin/env python3
"""Collisions de Réverie posées comme celles de Metano Town (PMU), et restauration exacte."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
import reverie_collisions as C
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['collisions'];data=C.charger();dec=json.JSONDecoder()
assert info['manifeste']=='tools/reverie_collisions.json.gz' and set(data['cartes'])==set(m['cartes'])==set(info['sha256_cartes_avant'])
assert info['bloquees']=={n:len(v['bloquer']) for n,v in data['cartes'].items()} and info['liberees']=={n:len(v['liberer']) for n,v in data['cartes'].items()}
assert len(data['cartes']['WaterfallVillageCapital']['bloquer'])==3602 and len(data['cartes']['WaterfallVillageCapital']['liberer'])==2133
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes());import reverie_decors_vides as _dv;raw=_dv.sans(raw,nom);a=raw.index(b'"obstacles":')+12;s=raw[a:].decode('utf-8');obs,e=dec.raw_decode(s)
 carte=data['cartes'][nom]
 assert not({tuple(c) for c in carte['bloquer']}&{tuple(c) for c in carte['liberer']}),nom
 assert all(obs[x][y]['Tags']==1 for x,y in carte['bloquer']) and all(obs[x][y]['Tags']==0 for x,y in carte['liberer']),nom
 C.annuler(obs,nom,data);restored=raw[:a]+json.dumps(obs,separators=(',',':'),ensure_ascii=False).encode('utf-8')+raw[a+len(s[:e].encode('utf-8')):]
 # la passe du tapis du café (calque 6) est postérieure : on la défait aussi avant de comparer
 import reverie_cafe_tapis as _ct,reverie_pont_nord as _pn
 la=restored.index(b'"Layers":')+9;lb=restored.index(b',"AssetName":',la);Ly=json.loads(restored[la:lb]);_dv.annuler(Ly);_pn.annuler(Ly);_ct.annuler(Ly);restored=restored[:la]+json.dumps(Ly,ensure_ascii=False,separators=(',',':')).encode()+restored[lb:]
 assert hashlib.sha256(restored).hexdigest()==ancien,nom
print('PASS : collisions Réverie conformes (10 cartes), restauration exacte.')
