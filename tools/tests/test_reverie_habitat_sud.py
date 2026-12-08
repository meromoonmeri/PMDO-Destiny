#!/usr/bin/env python3
"""Retouches du résidentiel : provenance locale, protection des décors et rejeu exact."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']
m=meta['retouches_habitat_sud']
fragments_avant={tuple(z['cellule']):z['contenu'] for z in meta['fragments_lacs']['cellules_avant']}
before={tuple(row['cellule']):row['contenu'] for row in m['cellules_avant']};rows={tuple(row['cellule']):row for row in m['cellules']};removed={tuple(row['cellule']):row['piste'] for row in m['pistes_retires']}
assert len(rows)==11 and len(removed)==4 and len(before)==15
assert set(removed)=={(0,169,348),(0,171,348),(1,168,348),(1,170,348)}
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");assert m['nombre_tuiles']==11 and len(bank)==meta['fragments_lacs']['nombre_tuiles_banque']==13
atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');p=R/m['extrait'];assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256_extrait'];source=Image.open(p).convert('RGBA');assert source.size==(22,21)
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
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['reflets_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for key,row in rows.items():
  i,x,y=key;cell=copy.deepcopy(layers[i]['Tiles'][x][y]);track=cell['Layers'].pop();u,v=row['tuile'];assert track=={'Frames':[{'Sheet':m['banque'],'TexLoc':{'X':u,'Y':v}}],'FrameLength':60}
  assert bank[u,v].tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes();old=before[key]
  if old:assert cell==old
  else:assert not cell['Layers']
 for key,track in removed.items():
  i,x,y=key;old=copy.deepcopy(before[key]);assert old['Layers'].count(track)==1;old['Layers'].remove(track);actual=layers[i]['Tiles'][x][y]
  assert actual==old if old['Layers'] else actual=={}
 if name=='WaterfallVillageCapital':ref=copy.deepcopy(layers)
 for (i,x,y),old in fragments_avant.items():layers[i]['Tiles'][x][y]=old
 for (i,x,y),old in before.items():layers[i]['Tiles'][x][y]=old
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:]
 assert hashlib.sha256(restored).hexdigest()==sha,name
assert ref
# Chaque pixel du masque provient du sol local à (-40,-40). Aucun objet ou
# animation ne l'occupe en avant, quelle que soit la phase.
pixels=0
for (i,x,y),row in rows.items():
 tile=bank[tuple(row['tuile'])]
 for py in range(8):
  for px in range(8):
   c=tile.getpixel((px,py))
   if not c[3]:continue
   X=x*8+px;Y=y*8+py;sx=X-40;sy=Y-40;assert c==source.getpixel((sx-742,sy-2392));r,g,b,a=c;assert a==255 and 170<=r<=230 and 185<=g<=235 and b<130 and g>=r-20
   under=Image.new('RGBA',(8,8))
   for tr in ref[0]['Tiles'][sx//8][sy//8].get('Layers',[]):
    f=tr['Frames'][0];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
    if im:under.alpha_composite(im)
   assert c==under.getpixel((sx%8,sy%8))
   for j in range(1,11):
    for tr in ref[j]['Tiles'][sx//8][sy//8].get('Layers',[]):
     for f in tr['Frames']:
      q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
      assert im is None or not im.getpixel((sx%8,sy%8))[3],('source',j,sx,sy)
   for j in range(4,11):
    for tr in ref[j]['Tiles'][x][y].get('Layers',[]):
     for f in tr['Frames']:
      q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
      assert im is None or not im.getpixel((px,py))[3],('objet',j,X,Y)
   pixels+=1
assert pixels==m['pixels_corriges']==315
print('PASS : 315 pixels de gazon local, 4 pistes de falaise retirées, 10 cartes réversibles et objets/obstacles inchangés.')
