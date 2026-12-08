#!/usr/bin/env python3
"""Le bassin rejoint l'écume de la cascade sud sans modifier les pistes sources."""
from pathlib import Path
from collections import deque
from PIL import Image,ImageChops
import gzip,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from render_ground_moteur import Planches
part=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['raccord_cascade_maison_sud'];assert len(part['cellules'])==32 and part['pistes_ajoutees']==48 and len(part['masques_verts_retires'])==6
raw=gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes());O=json.loads(raw.decode('utf-8-sig'))['Object'];layers=O['Layers']
for row in part['cellules']:
 i,x,y=row['cellule'];a,sx,sy=row['source'];assert i==3 and a==2 and x==sx and sy==255 and y in (254,255)
 tracks=layers[a]['Tiles'][sx][sy]['Layers'];selected=[tracks[j] for j in row['indices']];assert layers[i]['Tiles'][x][y]['Layers']==selected
 for tr in selected:
  assert len(tr['Frames']) in (1,4) and tr['FrameLength'] in (10,60)
for row in part['masques_verts_retires']:
 i,x,y=row['cellule'];assert i==10 and not layers[i]['Tiles'][x][y]
# Six images d'écume à durée 20, quatre de rive à durée 10 ; période commune 120.
for tick in range(0,120,10):
 water=Image.new('RGBA',(128,24));foam=Image.new('RGBA',(128,24))
 for i in (0,1,2,3,7):
  for x in range(32,48):
   for y in range(253,256):
    for tr in layers[i]['Tiles'][x][y].get('Layers',[]):
     fs=tr.get('Frames',[])
     if not fs:continue
     f=fs[(tick//max(1,tr.get('FrameLength',60)))%len(fs)];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if not im:continue
     if i==7 and f['Sheet']=='Reverie_Geo_13_Objets_frames':foam.alpha_composite(im,((x-32)*8,(y-253)*8))
     elif i<4:water.alpha_composite(im,((x-32)*8,(y-253)*8))
 blue=Image.new('L',water.size);blue.putdata([a if b>r+10 and g>r+10 and b>90 else 0 for r,g,b,a in water.getdata()]);hist=ImageChops.multiply(blue,foam.getchannel('A')).histogram();assert sum(hist[1:])>=70,(tick,sum(hist[1:]))

def free_grid(grid,w):
 W,H=len(grid),len(grid[0]);return bytearray(all(grid[x+dx][y+dy]==0 for dx in range(w) for dy in range(w)) for y in range(H-w+1) for x in range(W-w+1)),W-w+1,H-w+1
def labels(free,w,h):
 result=[0]*(w*h);n=0
 for i,v in enumerate(free):
  if not v or result[i]:continue
  n+=1;result[i]=n;q=deque([i])
  while q:
   p=q.popleft();x=p%w;y=p//w
   for z in (p-1 if x else -1,p+1 if x+1<w else -1,p-w if y else -1,p+w if y+1<h else -1):
    if z>=0 and free[z] and not result[z]:result[z]=n;q.append(z)
 return result
for name,record in part['obstacles'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);oa=raw.index(b'"obstacles":')+len(b'"obstacles":');oz=raw.index(b',"rand":',oa);after=json.loads(raw[oa:oz]);before=[[c['Tags'] for c in col] for col in after];changed=record['tags_avant']
 assert len(changed)==(16 if name.startswith(('WaterfallVillageCapital','reverie_residentiel')) else 0)
 for x,y,v in changed:assert y==254 and 32<=x<48 and v==0 and after[x][y]['Tags']==1;before[x][y]=v
 assert all(after[x][254]['Tags']==1 for x in range(32,48))
 ea=raw.index(b'"Entities":')+len(b'"Entities":');entities=json.loads(raw[ea:-2])
 for entity_layer in entities:
  for kind in ('MapChars','GroundObjects','Markers','Spawners'):
   for ent in entity_layer.get(kind,[]):
    c=ent.get('Collider',{});loc=ent.get('serializationLoc',{}) if kind=='MapChars' else {};x=c.get('X',0)+loc.get('X',0);y=c.get('Y',0)+loc.get('Y',0);w=c.get('Width',0);h=c.get('Height',0)
    if w and h:assert not (x<384 and x+w>256 and y<2040 and y+h>2032),(name,kind,ent.get('EntName'))
 grid=[[c['Tags'] for c in col] for col in after]
 for size in (1,2,3):
  of,w,h=free_grid(before,size);nf,_,_=free_grid(grid,size);ol=labels(of,w,h);nl=labels(nf,w,h);mapping={}
  for a,b in zip(ol,nl):
   if a and b:assert a not in mapping or mapping[a]==b,(name,size,a);mapping[a]=b
print('PASS : bassin raccordé, 12 instants, 10 variantes et connexité 8/16/24 pixels.')
