#!/usr/bin/env python3
"""Vérifie la bordure du grand lac et ses protections sur l'animation."""
from pathlib import Path
from PIL import Image
import gzip,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['grand_lac_berges']
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{meta['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{meta['banque']}.png").convert('RGBA');assert len(bank)==meta['nombre_tuiles']==496
obj=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];layers=obj['Layers'];rows=meta['cellules'];assert len(rows)==meta['nombre_cases']==675;sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr,reverie_finitions_ponctuelles as _fp;_fp.annuler(layers);_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
allowed={'Reverie_Geo_14_Paysages_composites','Reverie_Geo_03_Rivieres_eau','Reverie_Geo_04_Rives_et_transitions','Reverie_Geo_12_Eaux_frames','Destiny_Reverie_Rives_Sans_Fond','Destiny_Reverie_Raccords_Verts'}
def grass(p):
 r,g,b,a=p;return a==255 and 170<=r<=230 and 190<=g<=235 and g>=r-16 and 40<=b<=125
n=0
for row in rows:
 i,x,y=row['cellule'];assert i==10 and 34<=x<146 and 30<=y<102
 tile=bank[tuple(row['tuile'])];xx,yy=row['tuile'];assert tile.tobytes()==atlas.crop((xx*8,yy*8,xx*8+8,yy*8+8)).tobytes()
 ps=[j for j in range(64) if tile.getpixel((j%8,j//8))[3]];assert ps==row['pixels'];n+=len(ps)
 assert all(tile.getpixel((p%8,p//8)) in {(216,224,80,255),(224,224,104,255),(200,216,80,255)} for p in ps)
 cell=layers[i]['Tiles'][x][y];assert cell=={'AutoTileset':'','Associates':[],'Layers':[{'Frames':[{'Sheet':meta['banque'],'TexLoc':{'X':xx,'Y':yy}}],'FrameLength':60}],'NeighborCode':-1}
 for j in range(4,10):
  for t in layers[j]['Tiles'][x][y].get('Layers',[]):
   for f in t.get('Frames',[]):
    if not f['Sheet']:continue
    q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y'])
    if not pic:continue
    for p in ps:
     val=pic.getpixel((p%8,p//8))
     if f['Sheet'] not in allowed:assert val[3]==0,(x,y,f['Sheet'],p)
     else:assert not val[3] or grass(val),(x,y,f['Sheet'],p,val)
 # 42 instants parcourent les 4 phases de rive et les 7 phases d'écume.
 for tick in range(0,420,10):
  canvas=Image.new('RGBA',(8,8))
  for L in layers[:10]:
   if not L.get('Visible',True):continue
   for t in L['Tiles'][x][y].get('Layers',[]):
    frames=t.get('Frames',[])
    if frames:
     f=frames[(tick//max(1,t.get('FrameLength',60)))%len(frames)];q=f['TexLoc'];pic=Planches.tuile(f['Sheet'],q['X'],q['Y'])
     if pic:canvas.alpha_composite(pic)
  for p in ps:assert grass(canvas.getpixel((p%8,p//8))),(x,y,tick,p,canvas.getpixel((p%8,p//8)))
assert n==meta['nombre_pixels']==18225
print('PASS : 675 cases, 42 instants, uniquement herbe ; eaux et décors non recouverts.')
