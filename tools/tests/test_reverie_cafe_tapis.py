#!/usr/bin/env python3
"""Tapis du café : complet, devant les piliers, dix cartes restaurables."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
import reverie_cafe_tapis as C
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['tapis_cafe'];data=C.charger()
assert info['cases']==len(data['cellules'])==24 and info['decalage_lignes']==C.DECALAGE==1
SHEET='Reverie_Geo_08_Batiments_objets'
def tapis(case):return [t['Frames'][0]['TexLoc'] for t in case.get('Layers',[]) if t['Frames'] and t['Frames'][0].get('Sheet')==SHEET and 483<=t['Frames'][0]['TexLoc']['X']<=489 and 8<=t['Frames'][0]['TexLoc']['Y']<=10]
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes());import reverie_decors_vides as _dv;raw=_dv.sans(raw,nom);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);L=json.loads(raw[a:b])
 T=L[C.CALQUE]['Tiles']
 # rectangle complet de 6 × 3 cases, rangées 170 à 172
 attendu={(x,y) for x in range(C.X0,C.X1+1) for y in range(C.Y0+1,C.Y1+2)}
 trouve={(x,y) for x in range(200) for y in range(160,180) if tapis(T[x][y])}
 assert trouve==attendu,(nom,sorted(trouve^attendu))
 assert all(len(tapis(T[x][y]))==1 for x,y in attendu)
 # coin supérieur droit : tuile de frange (489,9) reprise là où (489,8) n'existe pas
 assert tapis(T[C.X1][C.Y0+1])==[{'X':489,'Y':9}],nom
 import reverie_pont_nord as _pn,reverie_decors_vides as _dv;_dv.annuler(L);_pn.annuler(L);C.annuler(L,data);restored=raw[:a]+json.dumps(L,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 assert hashlib.sha256(restored).hexdigest()==ancien,nom
print('PASS : tapis du café complet 6×3, devant les piliers, dix cartes restaurables.')
