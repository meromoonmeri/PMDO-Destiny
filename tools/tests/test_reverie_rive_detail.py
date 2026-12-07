#!/usr/bin/env python3
"""Les quatre images de la rivière restent originales ; seuls leurs pixels verts fixes sont masqués."""
from pathlib import Path
from PIL import Image
import gzip,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text(encoding='utf-8'))['retouches_metano']['rive_detail'];_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');o=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];n=0
for row in m['cellules']:
 i,x,y=row['cellule'];assert i==3;tr=o['Layers'][2]['Tiles'][x][y]['Layers'][0];assert tr['Frames']==row['frames_riviere'] and tr['FrameLength']==10 and len(tr['Frames'])==4
 base=Image.new('RGBA',(8,8))
 for t in o['Layers'][0]['Tiles'][x][y]['Layers']:
  assert len(t['Frames'])==1;f=t['Frames'][0];loc=f['TexLoc'];base.alpha_composite(Planches.tuile(f['Sheet'],loc['X'],loc['Y']))
 loc=tuple(row['tuile']);patch=bank[loc];assert patch.tobytes()==atlas.crop((loc[0]*8,loc[1]*8,loc[0]*8+8,loc[1]*8+8)).tobytes();f=o['Layers'][i]['Tiles'][x][y]['Layers'][0]['Frames'][0];assert f['Sheet']==m['banque'] and (f['TexLoc']['X'],f['TexLoc']['Y'])==loc
 frames=[]
 for f in tr['Frames']:
  q=f['TexLoc'];frames.append(Planches.tuile(f['Sheet'],q['X'],q['Y']))
 for py in range(8):
  for px in range(8):
   a=patch.getpixel((px,py));pixels=[f.getpixel((px,py)) for f in frames]
   masks=[z[3]==255 and 160<=z[0]<=224 and z[1]>=z[0] and z[1]>=112+z[2] and z[2]<130 for z in pixels]
   assert all(mask==masks[0] for mask in masks)
   if masks[0]:assert a==base.getpixel((px,py));n+=1
   else:assert a[3]==0,(x,y,px,py)
assert n==m['pixels']==25
print('PASS : 25 pixels fixes, 4 phases originales et chronométrage de la rivière préservés.')
