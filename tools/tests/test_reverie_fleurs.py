#!/usr/bin/env python3
"""Animations florales complètes et preuves de conservation des pistes voisines."""
from pathlib import Path
import copy,gzip,hashlib,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from audit_reverie_fleurs import inventaire
from render_ground_moteur import Planches
sys.path.insert(0,str(R/'tools'));import reverie_decors_vides as _dv;o=json.loads(_dv.sans(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()),'WaterfallVillageCapital').decode('utf-8-sig'))['Object'];rows=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['fleurs']['cellules'];assert len(rows)==5
old=copy.deepcopy(o)
for row in rows:
 i,x,y=row['cellule'];cell=old['Layers'][i]['Tiles'][x][y];op=row['operation']
 if op=='completer_cellule':
  si,sx,sy=row['source'];assert cell==o['Layers'][si]['Tiles'][sx][sy];old['Layers'][i]['Tiles'][x][y]={};cell={}
 elif op=='inserer_piste':assert cell['Layers'].pop(row['index'])==row['piste']
 else:assert op=='retirer_fragment_masque';cell['Layers'].insert(row['index'],row['piste'])
 assert hashlib.sha256(json.dumps(cell,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==row['sha256_avant']
# La piste supprimée était totalement masquée par les autres objets pour les cinq phases.
def render_cell(obj,x,y,k):
 canvas=Image.new('RGBA',(8,8))
 for layer in obj['Layers']:
  if not layer.get('Visible',True):continue
  for track in layer['Tiles'][x][y].get('Layers',[]):
   frames=track.get('Frames',[])
   if frames:
    f=frames[k%len(frames)];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y'])
    if im:canvas.alpha_composite(im)
 return canvas.tobytes()
assert all(render_cell(o,34,334,k)==render_cell(old,34,334,k) for k in range(5))
found=inventaire(o);assert len(found)==100 and not [r for r in found if r['manquantes']]
# Les trois nouvelles compositions sont complètes, localisées et réversibles.
added={('colorée',187,113),('colorée',30,365),('blanche3',160,365)}
assert added <= {(r['motif'],*r['origine']) for r in found}
previous=copy.deepcopy(o)
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel']
new_origins={(1496,904),(240,2920),(1280,2920)}
cells={tuple(r['cellule']) for r in meta['placements'] if tuple(r['origine_px']) in new_origins}
assert len(cells)==21
for r in meta['cellules_avant']:
 if tuple(r['cellule']) in cells:
  i,x,y=r['cellule'];previous['Layers'][i]['Tiles'][x][y]=r['contenu']
old_found=inventaire(previous);assert len(old_found)==97 and not [r for r in old_found if r['manquantes']]
print('PASS : 100 motifs floraux animés complets, dont trois nouveaux motifs réversibles.')
