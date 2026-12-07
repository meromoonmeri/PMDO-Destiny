#!/usr/bin/env python3
"""Pistes Métano : intégrité de la source, raccords et modifications limitées à l'eau."""
from pathlib import Path
from PIL import Image
import gzip,json,sys,copy,collections
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['animation_metano_rivieres']
ref=json.loads((R/'art/source/reverie_animation_metano/source.json').read_text());source=Image.open(R/'art/source/reverie_animation_metano/phases_extraites.png').convert('RGBA');atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile")
assert ref['commit']=='da6c2130d641507447e6386a5e47a296e8cb4c71';assert ref['colonnes']==32;assert len(ref['coordonnees'])==m['references_uniques']==422;assert source.tobytes()==atlas.tobytes();assert len(bank)==m['tuiles']==1688
obj=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];layers=obj['Layers'];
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
before={tuple(z['cellule']):z['avant'] for z in m['cellules']};records=m['pistes'];assert len(before)==m['cases']==588 and len(records)==m['nombre_pistes']==594
expected=copy.deepcopy(before);coords={tuple(v):i for i,v in enumerate(ref['coordonnees'])};sequences={};changed_pixels=0
for r in records:
 i,x,y=r['cellule'];assert i==2;cell=expected[i,x,y];t=cell['Layers'][r['piste']];assert t==r['avant'];old=t['Frames'][0];assert len(t['Frames'])==1 and t['FrameLength']==60 and old['Sheet']=='Reverie_Geo_03_Rivieres_eau';assert r['source_metano']==[old['TexLoc']['X']+48,old['TexLoc']['Y']]
 idx=coords[tuple(r['source_metano'])];expected_frames=[{'Sheet':m['banque'],'TexLoc':{'X':idx%32,'Y':idx//32+p*ref['lignes_par_phase']}} for p in range(4)];assert expected_frames==r['frames'];ims=[]
 for frame in expected_frames:
  q=frame['TexLoc'];im=bank[q['X'],q['Y']];assert im.tobytes()==source.crop((q['X']*8,q['Y']*8,q['X']*8+8,q['Y']*8+8)).tobytes();ims.append(im)
 orig=Planches.tuile(old['Sheet'],old['TexLoc']['X'],old['TexLoc']['Y']);assert orig.tobytes()==ims[0].tobytes()
 n=0
 for py in range(8):
  for px in range(8):
   vals=[im.getpixel((px,py)) for im in ims]
   if len(set(vals))>1:
    n+=1
    for red,green,blue,alpha in vals:assert alpha and blue>red+10 and green>red+10 and blue>90,(x,y,px,py,vals)
 assert n>0;changed_pixels+=n;t['Frames']=expected_frames;t['FrameLength']=10
for (i,x,y),cell in expected.items():assert cell==layers[i]['Tiles'][x][y],(i,x,y)
print('PASS : 594 pistes, 588 cases, 4 phases Métano exactes, seulement des pixels bleus varient et géométrie intacte ;',changed_pixels,'pixels animés.')
