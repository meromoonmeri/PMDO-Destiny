#!/usr/bin/env python3
"""Vérifie les retouches d'herbe sans toucher aux vagues et restaure les cartes."""
from pathlib import Path
import copy,gzip,hashlib,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from render_ground_moteur import Planches
from lib_tiles import read_tilesheet
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['herbe_berges_locales']
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');assert len(bank)==m['nombre_tuiles']==45
for (x,y),im in bank.items():assert im.tobytes()==atlas.crop((8*x,8*y,8*x+8,8*y+8)).tobytes()
assert len(m['placements'])==len(m['cellules_avant'])==m['nombre_cases']==67
assert sum(len(r['pixels']) for r in m['placements'])==m['nombre_pixels']==1860
original={tuple(r['cellule']):r['contenu'] for r in m['cellules_avant']}
def img(f):
 q=f['TexLoc'];return Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
def grass(p):
 r,g,b,a=p;return a==255 and 170<=r<=230 and 190<=g<=235 and g>=r-16 and 40<=b<=125
greens={(216,224,88),(224,224,112),(184,192,80),(200,216,80),(216,224,80)}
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
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['couture_capture_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for rec in m['placements']:
  i,x,y=rec['cellule'];assert i==3;cell=layers[i]['Tiles'][x][y];old=original[i,x,y];expected=copy.deepcopy(old) if old else {'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected['Layers'].append(rec['piste']);assert cell==expected
  f=rec['piste']['Frames'][0];p=bank[f['TexLoc']['X'],f['TexLoc']['Y']];points=set(rec['pixels']);assert points=={k for k,v in enumerate(p.getdata()) if v[3]}
  base=Image.new('RGBA',(8,8))
  for idx in (0,1):
   for tr in layers[idx]['Tiles'][x][y].get('Layers',[]):
    assert len(tr['Frames'])==1;im=img(tr['Frames'][0]);
    if im:base.alpha_composite(im)
  for k in points:
   pos=(k%8,k//8);assert grass(base.getpixel(pos)) and p.getpixel(pos)==base.getpixel(pos)
  for tr in old.get('Layers',[]):
   for f in tr['Frames']:
    im=img(f)
    if im:assert all(im.getpixel((k%8,k//8))[3]==0 for k in points)
  # The cycle of 4×10 and 4×60 tracks is 240 frames.
  for tr in layers[2]['Tiles'][x][y].get('Layers',[]):
   assert len(tr['Frames'])==1 or (len(tr['Frames'])==4 and tr['FrameLength'] in (10,60))
  for t in range(0,240,10):
   current=base.copy()
   for tr in layers[2]['Tiles'][x][y].get('Layers',[]):
    fs=tr['Frames'];im=img(fs[(t//max(1,tr['FrameLength']))%len(fs)])
    if im:current.alpha_composite(im)
   assert all(current.getpixel((k%8,k//8))[:3] in greens and current.getpixel((k%8,k//8))[3]==255 for k in points)
  layers[i]['Tiles'][x][y]=old
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : 67 raccords d’herbe contrôlés sur le cycle complet, dix cartes restaurables.')
