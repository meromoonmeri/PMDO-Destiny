#!/usr/bin/env python3
"""Fringe vide comme Metano Town : plus aucune tuile dessinée devant les personnages."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
import reverie_fringe_calques as F
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['calques_devant_personnages'];data=F.charger()
assert info['cases']==len(data['cellules'])==7959 and info['pistes_deplacees']==data['pistes_deplacees']==7959
assert info['vers_calque_8']==data['vers_calque_8']==7952 and info['vers_calque_9']==data['vers_calque_9']==7 and info['calque_fringe_apres']==0
assert m['pistes'][10]==0 and m['pistes'][8]>=7952
NOMS=['Base','Cliffs','River','Layer 4','Objects Under','Objects Under Anim','Objects','Objects Anim','Objects Over','Objects Over Anim','Fringe']
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc,reverie_decors_vides as _dv;raw=_rc.sans(_dv.sans(raw,nom),nom);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);L=json.loads(raw[a:b])
 # même squelette que Metano : onze calques, mêmes noms ; seul Fringe a Layer=4
 assert [l['Name'] for l in L]==NOMS and [l['Layer'] for l in L]==[0]*10+[4],nom
 assert all(not c.get('Layers') for col in L[10]['Tiles'] for c in col),nom
 assert sum(len(c.get('Layers',[])) for l in L[:10] for col in l['Tiles'] for c in col)==sum(m['pistes'][:10])-sum(m['decors_vides']['pistes_par_calque'][:10])-sum(m['finitions_ponctuelles']['pistes_par_calque'][:10]) or nom!='WaterfallVillageCapital'
 import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(L);_pn.annuler(L);_ct.annuler(L);F.annuler(L,data);restored=raw[:a]+json.dumps(L,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 assert hashlib.sha256(restored).hexdigest()==ancien,nom
print('PASS : Fringe vide dans 10 cartes, 7 959 pistes sous les personnages, ordre conservé et restauration exacte.')
