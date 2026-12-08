#!/usr/bin/env python3
"""Arbres PMU complets, superpositions conservées et variantes réversibles."""
from pathlib import Path
from PIL import Image
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
p=json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['arbres_bord_complets']
assert p['nombre_cases']==meta['nombre_cases']==len(p['cellules'])==163
assert p['delta_pistes']==meta['delta_pistes']==25 and meta['nombre_arbres']==2
assert p['placements']==[[193,101,190,101],[-1,227,0,227]]
_,bank=read_tilesheet(R/'game/Content/Tile/Reverie_Geo_08_Batiments_objets.tile');proof=Image.open(R/'art/source/reverie_arbres_pmu/arbre_reference.png').convert('RGBA')
assert proof.size==(80,72) and len(p['provenance'])==76
for rec in p['provenance']:
 dx,dy=rec['offset'];assert rec['local']==[113+dx,32+dy]
 assert bank[113+dx,32+dy].tobytes()==proof.crop((dx*8,dy*8,dx*8+8,dy*8+8)).tobytes()
stamp={tuple(r['offset']) for r in p['provenance']};assert len(stamp)==76
coords=set()
for rec in p['cellules']:
 i,x,y=rec['cellule'];ox,oy,nx,ny=rec['arbre'];assert i==6 and (i,x,y) not in coords;coords.add((i,x,y))
 def nontree(cell,tx,ty):
  other=[]
  for t in cell.get('Layers',[]):
   fs=t.get('Frames',[]);q=fs[0].get('TexLoc',{}) if fs else {}
   tree=len(fs)==1 and fs[0]['Sheet']=='Reverie_Geo_08_Batiments_objets' and q=={'X':113+x-tx,'Y':32+y-ty} and (x-tx,y-ty) in stamp
   if not tree:other.append(t)
  return other
 assert nontree(rec['avant'],ox,oy)==nontree(rec['apres'],nx,ny)
for name,sha in p['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc,reverie_decors_vides as _dv;raw=_rc.sans(_dv.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b]);import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers);obj=json.loads(raw.decode('utf-8-sig'))['Object']
 for ox,oy,nx,ny in p['placements']:
  for dx,dy in stamp:
   x,y=nx+dx,ny+dy
   cell=layers[6]['Tiles'][x][y];expected={'Sheet':'Reverie_Geo_08_Batiments_objets','TexLoc':{'X':113+dx,'Y':32+dy}}
   assert sum(len(t.get('Frames',[]))==1 and t['Frames'][0]==expected for t in cell.get('Layers',[]))==1
   olddx=x-ox;olddy=y-oy
   if not (0<=olddx<10 and (olddx,olddy) in stamp):assert obj['obstacles'][x][y]['Tags']==1,(name,x,y)
 for rec in p['cellules']:
  i,x,y=rec['cellule'];assert layers[i]['Tiles'][x][y]==rec['apres'];layers[i]['Tiles'][x][y]=rec['avant']
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : deux arbres PMU complets, pistes voisines conservées et dix cartes restaurables sans collision modifiée.')
