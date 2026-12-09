#!/usr/bin/env python3
"""Les lisières couvrent du gazon, jamais de l'eau ou des décors, dans toutes les phases testées."""
from pathlib import Path
from PIL import Image
import gzip,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
part=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['lisieres_naturelles'];_,bank=read_tilesheet(R/'game/Content/Tile'/f"{part['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{part['banque']}.png").convert('RGBA');assert len(bank)==part['nombre_tuiles']==5101
obj=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];layers=obj['Layers'];sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr,reverie_finitions_ponctuelles as _fp;_fp.annuler(layers);_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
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
rows=part['cellules'];assert len(rows)==part['nombre_cases']==7284
# Vérifier les lisières dans l'état précédant la nouvelle rive arrondie.
for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['eau_canonique']['cellules_avant']:
 i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
assert part['cases_rives']+part['cases_chemins']-part['cases_communes']==len(rows)
allow={'Reverie_Geo_14_Paysages_composites','Reverie_Geo_03_Rivieres_eau','Reverie_Geo_04_Rives_et_transitions','Reverie_Geo_12_Eaux_frames','Destiny_Reverie_Rives_Sans_Fond','Destiny_Reverie_Raccords_Verts','Destiny_Reverie_Animation_Rivieres','Reverie_Herbe_Vagues_051'}
def grass(p):
 r,g,b,a=p;return a==255 and 170<=r<=230 and 190<=g<=235 and g>=r-16 and 40<=b<=125
n=0;seen=set()
for row in rows:
 i,x,y=row['cellule'];assert i==10 and 0<x<199 and 0<y<371 and (x,y) not in seen;seen.add((x,y))
 tile=bank[tuple(row['tuile'])];xx,yy=row['tuile'];assert tile.tobytes()==atlas.crop((xx*8,yy*8,xx*8+8,yy*8+8)).tobytes()
 ps=[j for j in range(64) if tile.getpixel((j%8,j//8))[3]];assert f'{sum(1<<v for v in ps):016x}'==row['masque_bits'];n+=len(ps);assert all(tile.getpixel((p%8,p//8)) in {(216,224,80,255),(224,224,104,255),(200,216,80,255)} for p in ps)
 cell=layers[i]['Tiles'][x][y];assert cell=={'AutoTileset':'','Associates':[],'Layers':[{'Frames':[{'Sheet':part['banque'],'TexLoc':{'X':xx,'Y':yy}}],'FrameLength':60}],'NeighborCode':-1}
 for j in range(4,10):
  for tr in layers[j]['Tiles'][x][y].get('Layers',[]):
   for f in tr.get('Frames',[]):
    if not f['Sheet']:continue
    q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y'])
    if not pic:continue
    for p in ps:
     v=pic.getpixel((p%8,p//8))
     if f['Sheet'] not in allow:assert v[3]==0,(x,y,f['Sheet'],p)
     else:assert not v[3] or grass(v),(x,y,f['Sheet'],p,v)
 for tick in range(0,420,10):
  canvas=Image.new('RGBA',(8,8))
  for L in layers[:10]:
   if not L.get('Visible',True):continue
   for tr in L['Tiles'][x][y].get('Layers',[]):
    frames=tr.get('Frames',[])
    if frames:
     f=frames[(tick//max(1,tr.get('FrameLength',60)))%len(frames)];q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if pic:canvas.alpha_composite(pic)
  for p in ps:assert grass(canvas.getpixel((p%8,p//8))),(x,y,tick,p,canvas.getpixel((p%8,p//8)))
assert n==part['nombre_pixels']==196017
print('PASS : 7 284 cases, 42 instants : uniquement gazon, décors, eau et animations protégés.')
