#!/usr/bin/env python3
"""La cascade derrière Kecleon est animée et les données d'origine sont conservées."""
from pathlib import Path
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['cascade_boutique']
o=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];g=o['Layers'][2]['Tiles']
assert len(m['cellules'])==48
for row in m['cellules']:
 i,x,y=row['cellule'];assert i==2 and 73<=x<=80 and 106<=y<=111
 cell=copy.deepcopy(g[x][y]);added=cell['Layers'].pop();h=hashlib.sha256(json.dumps(cell,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest();assert h==row['sha256_avant']
 dx,dy=x-73,y-102
 assert added['FrameLength']==6 and len(added['Frames'])==4
 for k,f in enumerate(added['Frames']):
  assert f['Sheet']=='Reverie_Geo_11_Cascades_frames' and f['TexLoc']=={'X':dx+(0,9,18,18)[k],'Y':dy}
  im=Planches.tuile(f['Sheet'],f['TexLoc']['X'],f['TexLoc']['Y']);assert im is not None and im.getchannel('A').getextrema()==(255,255)
 ref=g[x][102]['Layers'][-1];assert ref['FrameLength']==added['FrameLength']
print('PASS : 48 pistes animées synchronisées, pistes statiques initiales conservées et 4 références opaques vérifiées : le fond statique ne transparaît pas.')
