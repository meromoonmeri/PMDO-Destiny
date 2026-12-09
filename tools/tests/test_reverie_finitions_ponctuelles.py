#!/usr/bin/env python3
"""Finitions ponctuelles : pieds des piliers du café, interstice du tapis, lisière du lac, monticule, rocher."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
import reverie_finitions_ponctuelles as F
from lib_tiles import read_tilesheet
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['finitions_ponctuelles'];data=F.charger()
assert info['cases_calques']==len(data['cellules'])==51 and info['cases_collision']==29 and info['banque']==F.BANQUE
assert info['pistes_par_calque']==[-10,0,0,-5,0,0,-16,0,-2,0,0]
assert set(i for i,*_ in data['cellules'])<={0,2,3,6,8}
_,bank=read_tilesheet(R/'game/Content/Tile'/f'{F.BANQUE}.tile');assert len(bank)==8 and len(data['cases_pieds'])==8
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes())
 assert hashlib.sha256(raw).hexdigest()==m['cartes'][nom]['sha256']
 a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);L=json.loads(raw[a:b])
 for i,x,y,av,ap in data['cellules']:assert L[i]['Tiles'][x][y]==ap
 # le café porte les huit tuiles de pieds sur le calque 6 ; plus de décor dans les zones nettoyées
 n=sum(1 for x in range(129,139) for y in range(166,174) for t in L[6]['Tiles'][x][y].get('Layers',[]) for f in t['Frames'] if f.get('Sheet')==F.BANQUE)
 assert n==8,(nom,n)
 for x in range(92,96):
  for y in range(344,348):assert not L[6]['Tiles'][x][y].get('Layers'),(nom,x,y)
 for x in range(122,125):
  for y in range(360,362):assert not L[6]['Tiles'][x][y].get('Layers'),(nom,x,y)
 assert not L[6]['Tiles'][49][40].get('Layers')
 assert hashlib.sha256(F.sans(raw,nom)).hexdigest()==ancien,nom
print('PASS : finitions ponctuelles (café, lac, monticule, rocher), dix cartes restaurables.')
