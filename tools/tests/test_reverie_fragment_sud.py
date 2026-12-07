#!/usr/bin/env python3
"""Le fragment coupé est retiré seul, sans modifier les obstacles du sud."""
from pathlib import Path
import gzip,json
R=Path(__file__).resolve().parents[2]
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['fragment_buches'];o=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];assert len(m['cellules'])==6
for row in m['cellules']:
 i,x,y=row['cellule'];assert i==4 and 100<=x<=102 and 366<=y<=367
 old=row['avant'];assert len(old['Layers'])==1 and len(old['Layers'][0]['Frames'])==1
 f=old['Layers'][0]['Frames'][0];assert f['Sheet']=='Reverie_Geo_09_Decors_sous' and f['TexLoc']=={'X':x-92,'Y':y-343}
 assert o['Layers'][i]['Tiles'][x][y]=={} and o['obstacles'][x][y]['Tags']==0
print('PASS : 6 cases du fragment tronqué retirées et obstacles conservés.')
