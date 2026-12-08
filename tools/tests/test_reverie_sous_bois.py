#!/usr/bin/env python3
"""Décors natifs de sous-bois : pistes, animation, espace libre et réversibilité."""
from pathlib import Path
from PIL import Image
import collections,copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from render_ground_moteur import Planches
from lib_tiles import read_tilesheet
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel'];assert m['nombre_elements']==16 and m['nombre_cases']==112
assert len(m['placements'])==len(m['cellules_avant'])==112
objects=collections.Counter((r['nom'],tuple(r['origine_px'])) for r in m['placements']);assert len(objects)==16
assert collections.Counter(k[0] for k in objects)=={'buisson':4,'pousse':4,'blanches':4,'fleurs':4}
old={tuple(r['cellule']):r['contenu'] for r in m['cellules_avant']}
source=R/m['preuve_metano'];proof=json.loads((source/'source.json').read_text());assert proof['commit']=='da6c2130d641507447e6386a5e47a296e8cb4c71'
atlas=Image.open(source/'tuiles_metano.png').convert('RGBA');refs={};banks={}
for r in proof['extraits']:
 n=r['planche_locale'];x,y=r['coord_locale'];u,v=r['extrait']
 if n not in banks:banks[n]=read_tilesheet(R/'game/Content/Tile'/f'{n}.tile')[1]
 assert banks[n][x,y].tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes();refs[n,x,y]=r
assert len(refs)==m['tuiles_reference_uniques']==55
for rec in m['placements']:
 for f in rec['piste']['Frames']:
  q=f['TexLoc'];assert (f['Sheet'],q['X'],q['Y']) in refs
for name,sha in m['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b]);obj=json.loads(raw.decode('utf-8-sig'))['Object']
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for _rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_rec['cellule'];layers[_i]['Tiles'][_x][_y]=_rec['avant']
 for rec in m['placements']:
  i,x,y=rec['cellule'];si,sx,sy=rec['source'];assert i==si and i in (6,7);track=rec['piste'];assert layers[si]['Tiles'][sx][sy].get('Layers',[]).count(track)==1
  previous=old[i,x,y];expected=copy.deepcopy(previous) if previous else {'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected['Layers'].append(track);assert layers[i]['Tiles'][x][y]==expected
  assert not previous.get('Layers');assert all(not l['Tiles'][x][y].get('Layers') for j,l in enumerate(layers[1:],1) if j!=i)
  tag=obj['obstacles'][x][y]['Tags'];assert tag==1 if rec['nom'] in ('buisson','pousse') else tag in (0,1)
  fs=track['Frames'];assert len(fs)==(5 if rec['nom']=='fleurs' else 3 if rec['nom']=='blanches' else 1)
  # Grass only: no new ornament covers sand, water or a concealed prop.
  ground=Image.new('RGBA',(8,8))
  for tr in layers[0]['Tiles'][x][y].get('Layers',[]):
   f=tr['Frames'][0];q=f['TexLoc'];tile=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
   if tile:ground.alpha_composite(tile)
  for frame in fs:
   q=frame['TexLoc'];tile=Planches.tuile(frame['Sheet'],q['X'],q['Y']);assert tile is not None
   for k,v in enumerate(tile.getdata()):
    if not v[3]:continue
    r,g,blue,alpha=ground.getpixel((k%8,k//8));assert alpha==255 and 170<=r<=230 and g>=185 and g>=r-16 and blue<130,(name,x,y,k,(r,g,blue,alpha))
  layers[i]['Tiles'][x][y]=previous
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : 16 ornements natifs sans obstacle modifié, animations conservées, dix cartes réversibles.')
