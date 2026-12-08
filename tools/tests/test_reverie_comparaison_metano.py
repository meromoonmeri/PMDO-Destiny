#!/usr/bin/env python3
"""Restauration des phases Métano : identité de source et tests des dix cartes."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys,collections
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['comparaison_eau_metano'];before={tuple(z['cellule']):z['contenu'] for z in m['cellules_avant']};assert len(before)==414 and len(m['pistes'])==m['nombre_pistes']==245;assert len(m['masques_rognés'])==169 and m['nombre_pixels_demasques']==927
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque']}.png").convert('RGBA');assert len(bank)==m['nombre_tuiles']==879
for (u,v),im in bank.items():assert im.tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes()
meta=json.loads((R/'art/source/reverie_phases_continues/source.json').read_text());source=Image.open(R/'art/source/reverie_phases_continues/phases_metano.png').convert('RGBA');coords={tuple(k):j for j,k in enumerate(meta['coordonnees'])};h=meta['lignes_par_phase'];assert len(coords)==m['references_uniques']==206 and meta['commit']=='da6c2130d641507447e6386a5e47a296e8cb4c71'
def image(f):
 q=f['TexLoc'];return Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
def eau(p):
 r,g,b,a=p;return a==255 and ((b>r+10 and g>r+10 and b>90) or (r>200 and g>210 and b>210))
expected=copy.deepcopy(before);transitions=collections.Counter();recordmap={};
for r in m['pistes']:
 k=tuple(r['cellule']);i,x,y=k;assert i==2;tr=expected[k]['Layers'][r['piste']];orig=copy.deepcopy(tr);f=orig['Frames'][0];q=f['TexLoc'];assert f['Sheet']=='Reverie_Geo_03_Rivieres_eau' and r['source_metano']==[q['X']+48,q['Y']];idx=coords[tuple(r['source_metano'])];frames=[{'Sheet':m['banque'],'TexLoc':{'X':idx%32,'Y':idx//32+p*h}} for p in range(4)];assert r['frames']==frames
 imgs=[]
 for p,fr in enumerate(frames):
  q=fr['TexLoc'];im=bank[q['X'],q['Y']];assert im.tobytes()==source.crop((q['X']*8,q['Y']*8,q['X']*8+8,q['Y']*8+8)).tobytes();imgs.append(im)
 assert imgs[0].tobytes()==image(f).tobytes();old=[image(orig['Frames'][p%len(orig['Frames'])]) for p in range(4)];assert all(old)
 for py in range(8):
  for px in range(8):
   a=[im.getpixel((px,py)) for im in old];b=[im.getpixel((px,py)) for im in imgs]
   if a!=b:assert all(eau(v) for v in a+b),('non-eau modifiée',k,px,py,a,b)
 tr['Frames']=frames;tr['FrameLength']=10;transitions[len(old) if len(orig['Frames'])==4 else 1]+=1;recordmap.setdefault((x,y),[]).append(r)
assert transitions=={4:213,1:32},transitions
for c in m['masques_rognés']:
 k=tuple(c['cellule']);i,x,y=k;assert i==3;t=expected[k]['Layers'][c['piste']];assert len(t['Frames'])==1 and t['Frames'][0]['Sheet']=='Destiny_Reverie_Coutures_Eau';old=image(t['Frames'][0]);new=bank[tuple(c['tuile'])];points=set(map(tuple,c['pixels']));assert points and len(points)==len(c['pixels'])
 for py in range(8):
  for px in range(8):
   p=old.getpixel((px,py));v=new.getpixel((px,py))
   if (px,py) in points:
    assert p==(128,216,224,255) and v==(0,0,0,0)
    assert any(len({bank[(f['TexLoc']['X'],f['TexLoc']['Y'])].getpixel((px,py)) for f in r['frames']})>1 for r in recordmap[x,y]),('pixel sans mouvement',x,y,px,py)
   else:assert v==p
 t['Frames'][0]={'Sheet':m['banque'],'TexLoc':{'X':c['tuile'][0],'Y':c['tuile'][1]}}
assert sum(len(c['pixels']) for c in m['masques_rognés'])==927
for name,sha in m['sha256_cartes_avant'].items():
 raw=gzip.decompress((R/'payload'/f'{name}.rsground.gz').read_bytes());sys.path.insert(0,str(R/'tools'));import reverie_collisions as _rc;import reverie_decors_vides as _dv0;raw=_rc.sans(_dv0.sans(raw,name),name);a=raw.index(b'"Layers":')+9;b=raw.index(b',"AssetName":',a);layers=json.loads(raw[a:b])
 sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr;_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
 for _tree in json.loads(gzip.decompress((R/'tools/reverie_arbres_bord.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_tree['cellule'];layers[_i]['Tiles'][_x][_y]=_tree['avant']
 for _rec in json.loads(gzip.decompress((R/'tools/reverie_falaises_sud.json.gz').read_bytes()))['cellules']:
  _i,_x,_y=_rec['cellule'];layers[_i]['Tiles'][_x][_y]=_rec['avant']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['sous_bois_naturel']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['chemins_restants']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['couture_capture_eau']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['herbe_berges_locales']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for (i,x,y),c in expected.items():assert layers[i]['Tiles'][x][y]==c,(name,i,x,y)
 for (i,x,y),c in before.items():layers[i]['Tiles'][x][y]=c
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
print('PASS : 245 pistes aux 4 phases Métano exactes, 927 pixels d’animation démasqués, décors protégés et 10 cartes réversibles.')
