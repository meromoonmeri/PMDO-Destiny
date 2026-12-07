#!/usr/bin/env python3
"""Restitution de deux fragments, sans déplacement ni modification des autres calques."""
from pathlib import Path
import copy,gzip,hashlib,json
R=Path(__file__).resolve().parents[2]
part=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];rows=part['arbres_interieurs']['cellules'];assert len(rows)==2
o=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];layers=o['Layers']
for row in rows:
 i,x,y=row['cellule'];si,sx,sy=row['source'];assert i==si==6 and 0<x<199 and 0<y<371
 cell=layers[i]['Tiles'][x][y];assert cell==layers[si]['Tiles'][sx][sy]
 assert cell['Layers'][0]['Frames'][0]==row['tuile']
 assert row['sha256_avant']==hashlib.sha256(json.dumps({},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
print('PASS : 2 fragments natifs d’arbres intérieurs restaurés ; données hors zones surveillées séparément.')
