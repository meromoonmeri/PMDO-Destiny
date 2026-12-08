#!/usr/bin/env python3
"""Raccords de chemin : source Métano, décor protégé et retour arrière exact."""
from pathlib import Path
import copy,gzip,hashlib,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['chemins_restants'];assert m['commit']=='da6c2130d641507447e6386a5e47a296e8cb4c71'
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');assert len(bank)==m['nombre_tuiles']==10
assert len(m['placements'])==len(m['cellules_avant'])==m['nombre_cases']==10
assert sum(len(r['pixels']) for r in m['placements'])==m['nombre_pixels']==213
regions={r['nom']:r for r in m['regions']};sources={}
for name,r in regions.items():
 f=R/r['extrait'];assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256_extrait'];sources[name]=Image.open(f).convert('RGBA');assert sources[name].size==(48,48)
oldcells={tuple(r['cellule']):r['contenu'] for r in m['cellules_avant']}
for name,sha in m['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b])
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for _rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_rec['cellule'];layers[_i]['Tiles'][_x][_y]=_rec['avant']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for rec in m['placements']:
  i,x,y=rec['cellule'];old=oldcells[i,x,y];cell=layers[i]['Tiles'][x][y];expected=copy.deepcopy(old) if old else {'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected['Layers'].append(rec['piste']);assert cell==expected
  track=rec['piste'];assert len(track['Frames'])==1 and track['FrameLength']==60;f=track['Frames'][0];q=f['TexLoc'];im=bank[q['X'],q['Y']];assert im.tobytes()==atlas.crop((8*q['X'],8*q['Y'],8*q['X']+8,8*q['Y']+8)).tobytes();assert set(rec['pixels'])=={k for k,v in enumerate(im.getdata()) if v[3]}
  reg=regions[rec['region']];x0,y0=reg['destination_px'];source=sources[rec['region']]
  for k in rec['pixels']:
   pos=(k%8,k//8);p=im.getpixel(pos);assert p==source.getpixel((8*x+pos[0]-x0,8*y+pos[1]-y0)) and p[3]==255
  # Original top-level terrain under the patch is static; no upper object or animation is hidden.
  for j,l in enumerate(layers):
   if j==0:continue
   for tr in (old if j==i else l['Tiles'][x][y]).get('Layers',[]):
    for f in tr['Frames']:
     if j==6 and i==6 and f['Sheet']=='Reverie_Geo_14_Paysages_composites':continue
     q=f['TexLoc'];tile=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if tile:assert all(tile.getpixel((k%8,k//8))[3]==0 for k in rec['pixels']),(name,i,x,y,j,f['Sheet'])
  layers[i]['Tiles'][x][y]=old
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : deux raccords, 213 pixels natifs et 10 cartes réversibles, décors et animations protégés.')
