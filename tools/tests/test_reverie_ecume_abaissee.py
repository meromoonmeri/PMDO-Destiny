#!/usr/bin/env python3
"""Écume abaissée : positions, animation et transparence des anciennes pistes cachées."""
from pathlib import Path
from PIL import Image,ImageChops
import collections,copy,gzip,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'));from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];record=m['ecume_sud_abaissee'];assert record['pistes_deplacees']==71 and record['decalage_pixels']==[0,8] and record['pistes_cascade_prolongees']==8
layers=None
for name in m['cartes']:
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());a=raw.index(b'"Layers":')+len(b'"Layers":');z=raw.index(b',"AssetName":',a);data=raw[a:z]
 if layers is None:layers=json.loads(data);reference=data
 else:assert data==reference,name
for x,y in record['sources_ecume']:
 tracks=layers[7]['Tiles'][x][y+1].get('Layers',[])
 assert any(len(t.get('Frames',[]))==6 and t.get('FrameLength')==20 and any(f['Sheet']=='Reverie_Geo_13_Objets_frames' for f in t['Frames']) for t in tracks),(x,y)
# Reconstruire les pistes exactes d'origine pour détecter une image, cadence
# ou piste perdue, même lorsqu'il y a plusieurs pistes dans une cellule.
before={tuple(row['cellule']):row['contenu'] for row in record['cellules_avant']}
after=copy.deepcopy(layers[7]['Tiles'])
for x,y in record['sources_ecume']:
 old=before[(7,x,y)].get('Layers',[])
 moved=[t for t in old if len(t.get('Frames',[]))==6 and t.get('FrameLength')==20 and any(f['Sheet']=='Reverie_Geo_13_Objets_frames' and 21<=f['TexLoc']['X']%18+18<=38 and 42<=f['TexLoc']['Y']<=48 for f in t['Frames'])]
 assert len(moved)==1,(x,y)
 track=moved[0];assert track in after[x][y+1].get('Layers',[]),(x,y)
 after[x][y+1]['Layers'].remove(track)
 after[x][y].setdefault('Layers',[]).append(track)
for (i,x,y),old in before.items():
 if i!=7:continue
 key=lambda t:json.dumps(t,sort_keys=True,separators=(',',':'))
 assert collections.Counter(map(key,after[x][y].get('Layers',[])))==collections.Counter(map(key,old.get('Layers',[]))),(x,y)
for x in range(36,44):
 src=[t for t in layers[2]['Tiles'][x][250].get('Layers',[]) if any(f['Sheet']=='Reverie_Geo_11_Cascades_frames' for f in t.get('Frames',[]))]
 assert len(src)==1 and layers[2]['Tiles'][x][251]['Layers']==src
# Trois traces de l'ancien décor sur couche 1 sont masquées dans chaque phase.
def draw(t,hide=False):
 im=Image.new('RGBA',(128,88))
 for i,L in enumerate(layers):
  if not L.get('Visible',True):continue
  for x in range(32,48):
   for y in range(247,258):
    for tr in L['Tiles'][x][y].get('Layers',[]):
     fs=tr.get('Frames',[])
     if not fs:continue
     if hide and i==1 and x==33 and len(fs)==6 and tr.get('FrameLength')==20 and any(f['Sheet']=='Reverie_Geo_13_Objets_frames' for f in fs):continue
     f=fs[(t//max(1,tr.get('FrameLength',60)))%len(fs)];q=f['TexLoc'];tile=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
     if tile:im.alpha_composite(tile,((x-32)*8,(y-247)*8))
 return im
for t in range(0,120,10):assert ImageChops.difference(draw(t),draw(t,True)).getbbox() is None,t
print('PASS : écume abaissée de 8 pixels, cascade prolongée, 12 instants et 10 variantes.')
