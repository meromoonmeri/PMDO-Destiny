#!/usr/bin/env python3
"""Paroi PMU : référence conservée, variantes réversibles et autres calques intacts."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
p=json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['falaises_sud']
assert p['banque']==meta['banque'] and len(p['cellules'])==meta['nombre_cases']==1219
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{p['banque']}.tile")
_,ground=read_tilesheet(R/'game/Content/Tile/Reverie_Geo_01_Sol_herbe.tile');grass=ground[477,189]
ref=Image.open(R/'art/source/reverie_falaises_pmu/reference.png').convert('RGBA')
proof=Image.open(R/'art/source/reverie_falaises_pmu/tuiles_locales.png').convert('RGBA')
assert len(bank)==24 and ref.size==proof.size==(32,48)
for k in range(4):
 for j in range(6):
  box=(k*8,j*8,k*8+8,j*8+8);original=ref.crop(box)
  if j in (0,5):
   tile=grass.copy();tile.alpha_composite(original)
  else:tile=original
  assert tile.tobytes()==proof.crop(box).tobytes()==bank[k,j].tobytes()
coords=set();delta=0
for r in p['cellules']:
 i,x,y=r['cellule'];assert i==1 and (x<36 or 44<=x<80) and 238<=y<=254
 assert (i,x,y) not in coords;coords.add((i,x,y))
 before=r['avant'];after=r['apres'];tracks=before.get('Layers',[])
 keep=[t for t in tracks if not t.get('Frames') or t['Frames'][0]['Sheet']!='Reverie_Geo_05_Falaises']
 assert after['Layers'][1:]==keep
 expected=57 if y==238 else 67 if y==254 else 58+((y-253)%4)
 assert r['reference']==[116+x%4,expected]
 f=after['Layers'][0]['Frames'][0];q=f['TexLoc'];assert f['Sheet']==p['banque'] and (q['X'],q['Y'])==(x%4,p['source_coord_y'].index(expected))
 delta+=len(after['Layers'])-len(tracks)
assert delta==p['delta_pistes']==meta['delta_pistes']
for name,sha in p['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b])
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for r in p['cellules']:
  i,x,y=r['cellule'];assert layers[i]['Tiles'][x][y]==r['apres'];layers[i]['Tiles'][x][y]=r['avant']
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : 1 219 cases PMU, animations non-falaise conservées, dix cartes restaurables et collisions inchangées.')
