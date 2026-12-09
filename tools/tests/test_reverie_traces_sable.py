#!/usr/bin/env python3
"""Traces rectangulaires : provenance native, protection des décors et lisières."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
m=json.loads((R/'tools/reverie_polish_manifest.json').read_text())['retouches_metano'];part=m['traces_sable_metano'];name=part['banque'];_,bank=read_tilesheet(R/'game/Content/Tile'/f'{name}.tile');atlas=Image.open(R/'art/reverie/tilesheets'/f'{name}.png').convert('RGBA');assert len(bank)==part['nombre_tuiles_banque']==308
layers=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object']['Layers'];sys.path.insert(0,str(R/'tools'));import reverie_fringe_calques as _fr,reverie_finitions_ponctuelles as _fp;_fp.annuler(layers);_fr.annuler(layers);import reverie_pont_nord as _pn,reverie_decors_vides as _dv,reverie_cafe_tapis as _ct;_dv.annuler(layers);_pn.annuler(layers);_ct.annuler(layers)
before={tuple(z['cellule']):z['contenu'] for z in part['cellules_avant']};regions={z['code']:z for z in part['regions']};sources={}
for code,r in regions.items():
 p=R/r['extrait'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256_extrait'];sources[code]=Image.open(p).convert('RGBA');assert sources[code].size==tuple(r['destination_px'][2:])
assert len(regions)==7 and len(part['cellules'])==152
seen=set();pixels=0
for row in part['cellules']:
 i,x,y=row['cellule'];key=(i,x,y);assert i==3 and key not in seen;seen.add(key);r=regions[row['region']];x0,y0,w,h=r['destination_px'];sx,sy,_,_=r['source_metano_px'];dx=x*8-x0;dy=y*8-y0;assert 0<=dx<w and 0<=dy<h
 if r['mode']=='flat':assert row['source_px']==[sx,sy] and (w,h)!=(0,0)
 else:assert row['source_px']==[sx+dx,sy+dy]
 tile=bank[tuple(row['tuile'])];u,v=row['tuile'];assert tile.tobytes()==atlas.crop((u*8,v*8,u*8+8,v*8+8)).tobytes();source=sources[row['region']].crop((dx,dy,dx+8,dy+8));mask=tile.getchannel('A');assert mask.getbbox()
 for p in range(64):
  xy=(p%8,p//8);a=tile.getpixel(xy)
  if a[3]:assert a[3]==255 and a[:3]==source.getpixel(xy)[:3];pixels+=1
 cell=copy.deepcopy(layers[3]['Tiles'][x][y]);tr=cell['Layers'].pop();assert tr=={'Frames':[{'Sheet':name,'TexLoc':{'X':u,'Y':v}}],'FrameLength':60};old=before[key]
 if old:assert cell==old
 else:assert not cell['Layers']
 # Le sol d'origine ne contient que des terrains. Les nouvelles pistes sont sous
 # les personnages et ne recouvrent jamais les éléments en avant, même animés.
 # Tout pixel modifié recouvrait visiblement du sol ou du sable, pas un objet.
 for p in range(64):
  xy=(p%8,p//8)
  if not mask.getpixel(xy):continue
  top=None
  for tr in layers[0]['Tiles'][x][y].get('Layers',[]):
   f=tr['Frames'][0];q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']) if f['Sheet'] else None
   if im and im.getpixel(xy)[3]:top=f['Sheet']
  assert top in {'Reverie_Geo_01_Sol_herbe','Reverie_Geo_02_Chemins_sable','Reverie_Geo_07_Terrains_mixtes','Destiny_Reverie_Chemins_Arrondis','Reverie_Raccords_Polish'},(key,xy,top)
 for j in range(1,11):
  for t in (old.get('Layers',[]) if j==3 else layers[j]['Tiles'][x][y].get('Layers',[])):
   for f in t.get('Frames',[]):
    if not f['Sheet'] or (j==3 and f['Sheet'] in {'Destiny_Reverie_Raccords_Verts',name}):continue
    q=f['TexLoc'];im=Planches.tuile(f['Sheet'],q['X'],q['Y']);assert im is not None
    for p in range(64):
     xy=(p%8,p//8);assert not (mask.getpixel(xy) and im.getpixel(xy)[3]),(key,j,f['Sheet'],xy)
# Lisières modifiées : uniquement soustraction du masque de la nouvelle piste.
clip_count=0
for (i,x,y),old in before.items():
 if i!=10:continue
 assert len(old['Layers'])==1;f=old['Layers'][0]['Frames'][0];q=f['TexLoc'];original=Planches.tuile(f['Sheet'],q['X'],q['Y']);row=next(z for z in part['cellules'] if z['cellule']==[3,x,y]);patch=bank[tuple(row['tuile'])];cell=layers[10]['Tiles'][x][y]
 if cell.get('Layers'):
  f=cell['Layers'][0]['Frames'][0];q=f['TexLoc'];current=Planches.tuile(f['Sheet'],q['X'],q['Y'])
 else:current=Image.new('RGBA',(8,8))
 for p in range(64):
  xy=(p%8,p//8);o=original.getpixel(xy);n=current.getpixel(xy)
  if patch.getpixel(xy)[3] and o[3]:assert n[3]==0;clip_count+=1
  else:assert n==o or (not n[3] and not o[3])
assert clip_count==part['pixels_lisiere_retires']==1154 and len(part['lisieres_retires'])==9
print(f'PASS : 7 zones, 152 cases, {pixels} pixels natifs, lisières découpées et décors protégés.')
