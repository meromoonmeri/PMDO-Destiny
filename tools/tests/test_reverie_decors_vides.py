#!/usr/bin/env python3
"""Décors dans l'herbe nue : posés sans rien couper, restaurables sur dix cartes."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
import reverie_decors_vides as D
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['decors_vides'];data=D.charger()
import reverie_finitions_ponctuelles as FP;fp=FP.charger();fp_c={(i,x,y) for i,x,y,_,_ in fp['cellules']}
assert info['decors']==data['decors']==166 and info['cases_calques']==len(data['cellules'])==463 and info['cases_bloquees']==51
assert sum(info['pistes_par_calque'])==454 and info['pistes_par_calque'][6]==418 and info['pistes_par_calque'][7]==36
assert set(i for i,*_ in data['cellules'])<={4,5,6,7,8,9} and set(data['obstacles'])==set(info['sha256_cartes_avant'])
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes())
 assert hashlib.sha256(raw).hexdigest()==m['cartes'][nom]['sha256']
 oa=raw.index(b'"obstacles":')+12;obs,_=json.JSONDecoder().raw_decode(raw[oa:].decode('utf-8'))
 fp_o={(x,y) for x,y,_,_ in fp['obstacles'].get(nom,[])}
 for x,y,av,ap in data['obstacles'][nom]:
  if (x,y) in fp_o:continue  # retouché ensuite par les finitions ponctuelles
  assert obs[x][y]['Tags']==ap==1 and av in (0,1)
 a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);L=json.loads(raw[a:b])
 for i,x,y,av,ap in data['cellules']:
  if (i,x,y) in fp_c:continue
  assert L[i]['Tiles'][x][y]==ap
 assert hashlib.sha256(D.sans(raw,nom)).hexdigest()==ancien,nom
 # les décors ne touchent que les calques d'objets 4 à 9
 assert all(i>=4 for i,*_ in data['cellules'])
print('PASS : décors dans l’herbe nue, 166 motifs, dix cartes restaurables.')
