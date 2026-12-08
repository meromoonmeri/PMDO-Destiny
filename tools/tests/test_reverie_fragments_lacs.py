#!/usr/bin/env python3
"""Petits fragments coupés : animations, herbe native et cartes préservées."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['fragments_lacs'];before={tuple(z['cellule']):z['contenu'] for z in m['cellules_avant']};rows={tuple(z['cellule']):z for z in m['cellules']};points={tuple(z) for z in m['points_herbe']};assert len(points)==11 and len(before)==4 and set(rows)=={(3,56,43),(3,57,43)}
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");assert len(bank)==m['nombre_tuiles_banque']==13
atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');original=None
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
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['reflets_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu'];
 for key,row in rows.items():
  i,x,y=key;cell=copy.deepcopy(layers[i]['Tiles'][x][y]);u,v=row['tuile'];assert cell['Layers'].pop()=={'Frames':[{'Sheet':m['banque'],'TexLoc':{'X':u,'Y':v}}],'FrameLength':60};assert cell==before[key];assert bank[u,v].tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes()
  actual={(x*8+px,y*8+py) for py in range(8) for px in range(8) if bank[u,v].getpixel((px,py))[3]};assert actual=={(X,Y) for X,Y in points if X//8==x and Y//8==y}
 assert layers[7]['Tiles'][141][260]=={}
 assert layers[6]['Tiles'][44][73]=={}
 assert before[6,44,73]['Layers'][0]['Frames'][0]=={'Sheet':'Reverie_Geo_08_Batiments_objets','TexLoc':{'X':246,'Y':40}}
 for (i,x,y),cell in before.items():layers[i]['Tiles'][x][y]=cell
 if name=='WaterfallVillageCapital':original=layers
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
assert original
for X,Y in points:
 x,y=X//8,Y//8;px,py=X%8,Y%8;tile=bank[tuple(rows[3,x,y]['tuile'])];v=tile.getpixel((px,py));base=original[0]['Tiles'][x][y]['Layers'][0]['Frames'][0];q=base['TexLoc'];assert v==Planches.tuile(base['Sheet'],q['X'],q['Y']).getpixel((px,py));r,g,b,a=v;assert a==255 and r>170 and g>185 and b<130
 anim=original[2]['Tiles'][x][y]['Layers'][0];assert anim['FrameLength']==10 and len(anim['Frames'])==4
 for f in anim['Frames']:
  q=f['TexLoc'];r,g,b,a=Planches.tuile(f['Sheet'],q['X'],q['Y']).getpixel((px,py));assert a and r<=101 and g<=109 and b<80
 for layer in original[3:]:
  for t in layer['Tiles'][x][y].get('Layers',[]):
   for f in t['Frames']:
    q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None;assert pic is None or not pic.getpixel((px,py))[3]
track=before[7,141,260]['Layers'][0];assert len(track['Frames'])==7 and track['FrameLength']==60
for j,f in enumerate(track['Frames']):
 q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
 pixels={(x,y) for y in range(8) for x in range(8) if pic and pic.getpixel((x,y))[3]}
 assert pixels==({(7,y) for y in range(3,8)} if j<2 else set())
# Aucune animation autour de la case supprimée n'a changé : la reconstitution
# des empreintes ci-dessus couvre tous les calques, entités et collisions.
print('PASS : 11 pixels locaux sur 4 phases, trait isolé sur 2 des 7 phases, fragment végétal, 10 cartes et données de jeu préservées.')
