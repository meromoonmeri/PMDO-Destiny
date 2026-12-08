#!/usr/bin/env python3
"""Pont nord : bords nets, aucun pixel d'eau cuit, ombre sur l'eau, dix cartes restaurables."""
from pathlib import Path
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
import reverie_pont_nord as C
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];info=m['pont_nord'];data=C.charger()
assert info['cases']==len(data['cellules'])==6*48+42 and info['pistes_remplacees']==288 and info['pistes_ombre_ajoutees']==42
banque=read_tilesheet(R/'game/Content/Tile/Destiny_Reverie_Pont_Nord.tile')[1]
assert set(banque)=={(c,r) for c in range(6) for r in range(8)}|{(6,0)}
# aucun pixel d'eau cuit (bleu 128,216,224) dans les planches ; bord droit = bord gauche retourné
unite=[[None]*48 for _ in range(64)]
for (c,r),im in banque.items():
 if c<6:
  for y in range(8):
   for x in range(8):unite[r*8+y][c*8+x]=im.getpixel((x,y))
assert not any(p[:3]==(128,216,224) and p[3] for row in unite for p in row)
assert all(row[47-i]==row[i] for row in unite for i in range(3))
assert all(row[0][3]==255 and row[47][3]==255 for row in unite)
ombre=banque[(6,0)]
assert all(ombre.getpixel((x,y))[3]==a for y in range(8) for x,a in enumerate((84,60,34))) and all(ombre.getpixel((x,y))[3]==0 for y in range(8) for x in range(3,8))
for nom,ancien in info['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{nom}.rsground.gz').read_bytes());import reverie_decors_vides as _dv;raw=_dv.sans(raw,nom);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);L=json.loads(raw[a:b]);T=L[C.CALQUE]['Tiles']
 for x in range(C.COL0,C.COL1+1):
  for y in range(C.LIG0,C.LIG1+1):
   fs=[t['Frames'][0] for t in T[x][y]['Layers'] if t['Frames'][0].get('Sheet')==C.BANQUE]
   assert len(fs)==1 and fs[0]['TexLoc']=={'X':x-C.COL0,'Y':(y-C.LIG0)%8},(nom,x,y)
   assert not any(t['Frames'][0].get('Sheet')==C.ANCIENNE and 56<=t['Frames'][0]['TexLoc']['X']<=61 and 131<=t['Frames'][0]['TexLoc']['Y']<=138 for t in T[x][y]['Layers'])
 assert sum(1 for y in range(372) for t in T[C.OMBRE_COL][y].get('Layers',[]) if t['Frames'][0].get('Sheet')==C.BANQUE and t['Frames'][0]['TexLoc']=={'X':6,'Y':0})==42
 C.annuler(L,data);restored=raw[:a]+json.dumps(L,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 assert hashlib.sha256(restored).hexdigest()==ancien,nom
print('PASS : pont nord net, banque sans pixel d’eau figé, ombre sur l’eau, dix cartes restaurables.')
