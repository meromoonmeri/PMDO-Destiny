#!/usr/bin/env python3
"""Reflets : réversibilité des dix cartes et protection de chaque pixel couvert."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['reflets_eau'];old={tuple(r['cellule']):r['contenu'] for r in m['cellules_avant']};records={tuple(r['cellule']):r['piste'] for r in m['pistes']};assert len(old)==len(records)==m['nombre_pistes']==564;assert len(m['motifs'])==m['nombre_motifs']==94
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');assert len(bank)==24
for (u,v),im in bank.items():assert im.tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes()
ref=None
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
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['herbe_berges_locales']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['comparaison_eau_metano']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['eau_canonique']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for (i,x,y),track in records.items():
  cell=copy.deepcopy(layers[i]['Tiles'][x][y]);assert cell['Layers'].pop()==track;assert track['FrameLength']==10 and len(track['Frames'])==4
  if old[i,x,y]:assert cell==old[i,x,y]
  else:assert not cell['Layers']
  layers[i]['Tiles'][x][y]=old[i,x,y]
 if name=='WaterfallVillageCapital':ref=layers
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
assert ref is not None
colors={(128,216,224),(131,218,230),(48,200,248),(55,207,255)};pixel_count=0
for (i,x,y),track in records.items():
 ims=[bank[f['TexLoc']['X'],f['TexLoc']['Y']] for f in track['Frames']]
 for py in range(8):
  for px in range(8):
   if not any(im.getpixel((px,py))[3] for im in ims):continue
   pixel_count+=1;under=Image.new('RGBA',(8,8))
   for layer,lay in enumerate(ref):
    for tr in lay['Tiles'][x][y].get('Layers',[]):
     pics=[]
     for frame in tr['Frames']:
      q=frame['TexLoc'];pic=Planches.tuile(frame['Sheet'],q['X'],q['Y']) if frame['Sheet'] else None;pics.append(pic.getpixel((px,py)) if pic else (0,0,0,0))
     assert len(set(pics))==1,('animation existante',layer,x,y,px,py)
     if layer>i:assert not pics[0][3],('recouvrement',layer,x,y,px,py)
     if pics[0][3]:under.putpixel((px,py),pics[0])
   assert under.getpixel((px,py))[:3] in colors,('fond non eau',x,y,px,py,under.getpixel((px,py)))
for x,y,i in m['motifs']:
 # Les six petites pistes forment ensemble quatre états réellement distincts.
 sequences=[]
 for phase in range(4):
  signatures=[]
  for dy in range(3):
   for dx in range(2):
    frame=records[i,x+dx,y+dy]['Frames'][phase];q=frame['TexLoc'];signatures.append(bank[q['X'],q['Y']].tobytes())
  sequences.append(b''.join(signatures))
 assert len(set(sequences))==4
print(f'PASS : 94 motifs, 564 pistes, {pixel_count} pixels protégés sur 4 phases, 10 cartes réversibles, collisions et autres données intactes.')
