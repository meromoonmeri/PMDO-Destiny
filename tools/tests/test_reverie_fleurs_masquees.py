#!/usr/bin/env python3
"""Rejoue les 15 retouches florales et vérifie l'absence de superposition des fleurs déplacées."""
from pathlib import Path
from PIL import Image,ImageChops
import collections,copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from render_ground_moteur import Planches
obj=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];part=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['fleurs_masquees'];plans=part['plans'];rows={tuple(r['cellule']):r for r in part['cellules']};assert len(rows)==128
assert collections.Counter(p['operation'] for p in plans)=={'retirer':7,'deplacer':8}
expected={key:copy.deepcopy(row['avant']) for key,row in rows.items()}
for plan in plans:
 for p in plan['pistes']:
  key=tuple(p['origine']);cell=expected[key];assert cell['Layers'].count(p['piste'])==1;cell['Layers'].remove(p['piste'])
  if not cell['Layers']:expected[key]={}
for plan in plans:
 if plan['operation']!='deplacer':continue
 dx,dy=plan['decalage']
 for p in plan['pistes']:
  li,x,y=p['origine'];dest=tuple(p['destination']);assert dest==(7,x+dx,y+dy);assert not expected[dest].get('Layers')
  expected[dest]={'AutoTileset':'','Associates':[],'Layers':[p['piste']],'NeighborCode':-1}
  mask=Image.new('L',(8,8))
  for f in p['piste']['Frames']:
   q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']);assert im is not None;mask=ImageChops.lighter(mask,im.getchannel('A'))
  for j,L in enumerate(obj['Layers'][1:],1):
   for tr in L['Tiles'][dest[1]][dest[2]].get('Layers',[]):
    if j==7 and tr==p['piste']:continue
    for f in tr.get('Frames',[]):
     if not f['Sheet']:continue
     q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']);assert im is not None
     assert not ImageChops.multiply(mask,im.getchannel('A')).getbbox(),(plan['origine'],dest,j)
delta=[0]*11
for (i,x,y),row in rows.items():
 actual=obj['Layers'][i]['Tiles'][x][y];assert actual==expected[i,x,y]
 assert hashlib.sha256(json.dumps(actual,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==row['sha256_apres']
 delta[i]+=len(actual.get('Layers',[]))-len(row['avant'].get('Layers',[]))
assert delta==part['delta_pistes'] and sum(delta)==-45
print('PASS : 8 fleurs déplacées sans chevauchement pour toutes les phases ; 7 retirées ; autres pistes conservées.')
