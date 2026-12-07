#!/usr/bin/env python3
"""Le détourage ne retire que l'herbe des 62 images de rive d'origine."""
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['bassins']['raccord_herbe']
size,bank=read_tilesheet(R/'game/Content/Tile'/(m['banque']+'.tile'))
assert size==8 and len(bank)==len(m['references'])==62 and len(m['cellules'])==38
colors={tuple(c) for c in m['couleurs_effacees']}; assert len(colors)==5
count=0
for ref in m['references']:
 f=ref['origine'];p=f['TexLoc'];origin=Planches.tuile(f['Sheet'],p['X'],p['Y']);new=bank[tuple(ref['tuile'])]
 assert origin and origin.size==new.size==(8,8)
 changed=[]
 for y in range(8):
  for x in range(8):
   old=origin.getpixel((x,y));now=new.getpixel((x,y));pos=y*8+x
   if old[3] and old[:3] in colors:
    assert now==(0,0,0,0);changed.append(pos)
   else:assert now==old,(f,x,y,old,now)
 assert changed==ref['pixels_transparents']
 count+=len(changed)
assert count==m['pixels_cle_chaque_reference']==1719
print('PASS : 62 images de rive, uniquement les pixels de fond vert supprimés ; eau et autres pixels inchangés.')
