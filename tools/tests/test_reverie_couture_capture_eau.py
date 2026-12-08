#!/usr/bin/env python3
"""Raccord animé local : provenance des pixels, protection du terrain et réversibilité."""
from pathlib import Path
import copy,gzip,hashlib,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['couture_capture_eau']
source=Image.open(R/m['source']/'phases_extraites.png').convert('RGBA');meta=json.loads((R/m['source']/'source.json').read_text());assert meta['commit']=='da6c2130d641507447e6386a5e47a296e8cb4c71'
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');assert len(bank)==m['nombre_tuiles']==24
assert len(m['placements'])==len(m['cellules_avant'])==m['nombre_cases']==6
assert sum(len(r['pixels']) for r in m['placements'])==m['nombre_pixels']==120
original={tuple(r['cellule']):r['contenu'] for r in m['cellules_avant']};oldmoving=newmoving=0
for name,sha in m['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b])
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for _rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_rec['cellule'];layers[_i]['Tiles'][_x][_y]=_rec['avant']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['chemins_restants']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for rec in m['placements']:
  i,x,y=rec['cellule'];assert i==3;cell=layers[i]['Tiles'][x][y];old=original[i,x,y];expected=copy.deepcopy(old) if old else {'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected['Layers'].append(rec['piste']);assert cell==expected
  assert len(rec['piste']['Frames'])==4 and rec['piste']['FrameLength']==10
  for p,f in enumerate(rec['piste']['Frames']):
   q=f['TexLoc'];im=bank[q['X'],q['Y']];assert im.tobytes()==atlas.crop((8*q['X'],8*q['Y'],8*q['X']+8,8*q['Y']+8)).tobytes();assert set(rec['pixels'])=={k for k,v in enumerate(im.getdata()) if v[3]}
   for k in rec['pixels']:
    X=x*8+k%8;Y=y*8+k//8;v=im.getpixel((k%8,k//8));assert v==source.getpixel((X-1160,p*64+Y-1024));assert v[3]==255 and v[2]>v[0]+10 and v[1]>v[0]+10
  # Check all four phases under the patch are also water, and that no upper decoration is covered.
  for t in range(0,240,10):
   base=Image.new('RGBA',(8,8))
   for j in range(4):
    data=old if j==3 else layers[j]['Tiles'][x][y]
    for tr in data.get('Layers',[]):
     fs=tr['Frames'];f=fs[(t//max(1,tr['FrameLength']))%len(fs)];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if im:base.alpha_composite(im)
   for k in rec['pixels']:
    r,g,blue,alpha=base.getpixel((k%8,k//8));assert alpha==255 and blue>r+10 and g>r+10,(name,x,y,k,t,(r,g,blue,alpha))
   for j in range(4,len(layers)):
    for tr in layers[j]['Tiles'][x][y].get('Layers',[]):
     fs=tr['Frames'];f=fs[(t//max(1,tr['FrameLength']))%len(fs)];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if im:assert all(im.getpixel((k%8,k//8))[3]==0 for k in rec['pixels'])
  layers[i]['Tiles'][x][y]=old
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : 6 cellules, 120 pixels d’eau natifs, 4 phases, 10 cartes restaurables ; terrain et décors protégés.')
