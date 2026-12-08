#!/usr/bin/env python3
"""Rejeu exact, provenance Métano et protection pixel par pixel des raccords."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
meta=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];m=meta['eau_canonique'];prev=meta['reflets_eau'];old={tuple(z['cellule']):z['contenu'] for z in m['cellules_avant']};orig_prev={tuple(z['cellule']):z['contenu'] for z in prev['cellules_avant']};assert len(old)==1768
assert len(m['motifs_ajoutes_retires'])==39 and len(m['reflets_ajoutes_retires'])==234 and len(m['reflets_ajoutes_synchronises'])==330
assert len(m['reflets_anciens_canonises'])==270 and len(m['pistes_riviere_canonisees'])==82 and len(m['coutures'])==926
_,bank=read_tilesheet(R/'game/Content/Tile'/f"{m['banque_coutures']}.tile");atlas=Image.open(R/'art/reverie/tilesheets'/f"{m['banque_coutures']}.png").convert('RGBA');assert len(bank)==m['nombre_tuiles']==271
for (u,v),im in bank.items():assert im.tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes()
source=json.loads((R/'art/source/reverie_eau_canonique/source.json').read_text());coords={tuple(k):i for i,k in enumerate(source['coordonnees'])};src=Image.open(R/'art/source/reverie_eau_canonique/phases_rivieres_metano.png').convert('RGBA');rows=source['lignes_par_phase']
def norm(im):
 im=im.copy();p=im.load()
 for y in range(8):
  for x in range(8):
   if p[x,y]==(131,218,230,255):p[x,y]=(128,216,224,255)
 return im.tobytes()
def native(track,dx,dy):
 assert track['FrameLength']==10 and track['Frames']==[{'Sheet':prev['banque'],'TexLoc':{'X':dx,'Y':3*k+dy}} for k in range(4)]
def tile(f):
 q=f['TexLoc'];return Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
expected=copy.deepcopy(old)
for key in m['reflets_ajoutes_retires']:
 k=tuple(key);expected[k]=copy.deepcopy(orig_prev[k])
for row in m['reflets_ajoutes_synchronises']:
 k=tuple(row['cellule']);track=expected[k]['Layers'][row['piste']];first=track['Frames'][0]['TexLoc'];dx=first['X'];dy=first['Y']%3;track['Frames']=[{'Sheet':prev['banque'],'TexLoc':{'X':dx,'Y':3*p+dy}} for p in range(4)]
for row in m['reflets_anciens_canonises']:
 k=tuple(row['cellule']);t=expected[k]['Layers'][row['piste']];assert t['FrameLength']==60 and len(t['Frames'])==3 and t['Frames'][0]['Sheet']=='Reverie_Corrections_Audit';dx,dy=row['fragment'];t['FrameLength']=10;t['Frames']=[{'Sheet':prev['banque'],'TexLoc':{'X':dx,'Y':3*p+dy}} for p in range(4)];native(t,dx,dy)
for row in m['pistes_riviere_canonisees']:
 k=tuple(row['cellule']);t=expected[k]['Layers'][row['piste']];assert t['FrameLength']==60 and len(t['Frames'])==5
 assert tile(t['Frames'][3]).tobytes()==tile(t['Frames'][4]).tobytes();u=coords[tuple(row['source_metano'])]
 for p in range(4):
  im=src.crop((u%32*8,(u//32+p*rows)*8,u%32*8+8,(u//32+p*rows)*8+8));assert norm(im)==norm(tile(t['Frames'][p]))
 t['Frames']=t['Frames'][:4];t['FrameLength']=10
for row in m['coutures']:
 k=tuple(row['cellule']);assert k[0]==3;uv=tuple(row['tuile']);im=bank[uv];pixels=[p for p in im.getdata() if p[3]];assert len(pixels)==row['pixels'] and set(pixels)=={tuple(m['couleur_apres'])}
 c=expected[k]
 if not c:c={'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected[k]=c
 c['Layers'].append({'Frames':[{'Sheet':m['banque_coutures'],'TexLoc':{'X':uv[0],'Y':uv[1]}}],'FrameLength':60})
# La rive a été copiée en quatre phases sous les personnages ; seules deux
# lisières de premier plan sont rognées là où elles couvriraient le nouveau bord.
rive=m['rive_maison_rose'];assert len(rive['placements'])==15 and len(rive['lisieres_rognées'])==2 and rive['pixels']==480
_,rbank=read_tilesheet(R/'game/Content/Tile'/f"{rive['banque']}.tile");ratlas=Image.open(R/'art/reverie/tilesheets'/f"{rive['banque']}.png").convert('RGBA');assert len(rbank)==rive['nombre_tuiles']==62
for (u,v),im in rbank.items():assert im.tobytes()==ratlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes()
srcshore=Image.open(R/'art/source/reverie_rive_arrondie/phases_extraites.png').convert('RGBA');maskshore=Image.open(R/'art/source/reverie_rive_arrondie/masque.png').convert('L');x0,y0,x1,y1=rive['destination_px'];assert sum(bool(v) for v in maskshore.getdata())==480
for row in rive['placements']:
 k=tuple(row['cellule']);i,x,y=k;assert i==9;t=row['piste'];assert t['FrameLength']==10 and len(t['Frames'])==4
 c=expected[k]
 if not c:c={'AutoTileset':'','Associates':[],'Layers':[],'NeighborCode':-1};expected[k]=c
 c['Layers'].append(t)
 for p,frame in enumerate(t['Frames']):
  q=frame['TexLoc'];im=rbank[q['X'],q['Y']]
  for py in range(8):
   for px in range(8):
    X=x*8+px-x0;Y=y*8+py-y0;v=im.getpixel((px,py))
    if 0<=X<48 and 0<=Y<20 and maskshore.getpixel((X,Y)):assert v==srcshore.getpixel((X,Y+20*p))
    else:assert v[3]==0
for row in rive['lisieres_rognées']:
 k=tuple(row['cellule']);i,x,y=k;assert i==10;t=expected[k]['Layers'][row['piste']];f=t['Frames'][0];oldim=tile(f);newim=rbank[tuple(row['tuile'])]
 for py in range(8):
  for px in range(8):
   X=x*8+px-x0;Y=y*8+py-y0;inside=0<=X<48 and 0<=Y<20 and maskshore.getpixel((X,Y))
   assert newim.getpixel((px,py))==((0,0,0,0) if inside and oldim.getpixel((px,py))[3] else oldim.getpixel((px,py)))
 t['Frames'][0]={'Sheet':rive['banque'],'TexLoc':{'X':row['tuile'][0],'Y':row['tuile'][1]}}
assert sum(z['pixels'] for z in m['coutures'])==m['pixels_coutures']==42206
original=None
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
 for row in json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano']['comparaison_eau_metano']['cellules_avant']:
  i,x,y=row['cellule'];layers[i]['Tiles'][x][y]=row['contenu']
 for (i,x,y),cell in expected.items():assert layers[i]['Tiles'][x][y]==cell,(name,i,x,y)
 for (i,x,y),cell in old.items():layers[i]['Tiles'][x][y]=cell
 if name=='WaterfallVillageCapital':original=layers
 restored=raw[:a]+json.dumps(layers,ensure_ascii=False,separators=(',',':')).encode()+raw[b:];assert hashlib.sha256(restored).hexdigest()==sha,name
assert original
# Pour toute combinaison de phases des pistes inférieures, le pixel couvert est
# strictement l'ancien bleu plat ; les pistes de la couche 3 sont transparentes.
for row in m['coutures']:
 _,x,y=row['cellule'];patch=bank[tuple(row['tuile'])]
 for py in range(8):
  for px in range(8):
   if not patch.getpixel((px,py))[3]:continue
   possible={(0,0,0,0)}
   for i in range(4):
    for tr in original[i]['Tiles'][x][y].get('Layers',[]):
     values=[(tile(f).getpixel((px,py)) if tile(f) else (0,0,0,0)) for f in tr['Frames']]
     if i==3:assert all(not v[3] for v in values),('couche 3',x,y,px,py)
     else:
      assert all(v[3] in (0,255) for v in values),('alpha partiel',x,y,px,py)
      possible=(possible if any(v[3]==0 for v in values) else set())|{v for v in values if v[3]==255}
   assert possible=={tuple(m['couleur_avant'])},('fond variable',x,y,px,py,possible)
# Les nouveaux pixels des anciens reflets ne peuvent couvrir que de l'eau,
# quelles que soient les phases des pistes situées au-dessous d'eux.
for row in m['reflets_anciens_canonises']:
 i,x,y=row['cellule'];ti=row['piste'];dx,dy=row['fragment'];frames=[Planches.tuile(prev['banque'],dx,3*p+dy) for p in range(4)]
 for py in range(8):
  for px in range(8):
   if not any(im.getpixel((px,py))[3] for im in frames):continue
   possible={(0,0,0,0)}
   for j in range(i+1):
    for n,tr in enumerate(original[j]['Tiles'][x][y].get('Layers',[])):
     if j==i and n>=ti:break
     values=[(tile(f).getpixel((px,py)) if tile(f) else (0,0,0,0)) for f in tr['Frames']];assert all(v[3] in (0,255) for v in values)
     possible=(possible if any(v[3]==0 for v in values) else set())|{v for v in values if v[3]==255}
   assert all(a==255 and r<185 and g>r+10 and b>r+10 and b>90 for r,g,b,a in possible),('reflet hors eau',i,x,y,px,py,possible)
# Source de la courbe : quatre rendus issus des pistes réellement présentes.
raw=gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes());obj=json.loads(raw.decode('utf-8-sig'))['Object'];current=obj['Layers'];sx0,sy0,sx1,sy1=rive['source_px']
for phase in range(4):
 source_im=Image.new('RGBA',(48,20))
 for layer in current:
  for x in range(sx0//8,(sx1+7)//8):
   for y in range(sy0//8,(sy1+7)//8):
    for tr in layer['Tiles'][x][y].get('Layers',[]):
     fs=tr['Frames'];f=fs[(phase*10//max(1,tr['FrameLength']))%len(fs)];pic=tile(f)
     if pic:source_im.alpha_composite(pic,(x*8-sx0,y*8-sy0))
 assert source_im.tobytes()==srcshore.crop((0,20*phase,48,20*(phase+1))).tobytes()
for py in range(20):
 for px in range(48):
  if not maskshore.getpixel((px,py)):continue
  X=x0+px;Y=y0+py;x=X//8;y=Y//8;ix=X%8;iy=Y%8
  assert obj['obstacles'][x][y]['Tags']!=0,('rive sur passage',X,Y)
  for i in range(4,10):
   for tr in original[i]['Tiles'][x][y].get('Layers',[]):
    for f in tr['Frames']:
     pic=tile(f);assert pic is None or not pic.getpixel((ix,iy))[3],('décor sur la rive',i,X,Y)
print('PASS : 10 cartes réversibles ; 270 reflets et 82 pistes aux phases Métano ; 42 206 pixels de raccords et 480 pixels de rive arrondie vérifiés.')
