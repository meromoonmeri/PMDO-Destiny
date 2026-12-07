#!/usr/bin/env python3
"""Vérifie les raccords, les pistes d’origine et les pixels modifiés en bord de rive."""
from pathlib import Path
from PIL import Image
import copy,gzip,hashlib,json,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'))
from lib_tiles import read_tilesheet
from render_ground_moteur import Planches
meta=json.loads((R/'art/source/reverie_raccords_metano/manifeste_arrondis.json').read_text(encoding='utf-8'));name=meta['banque'];_,bank=read_tilesheet(R/'game/Content/Tile'/f'{name}.tile');atlas=Image.open(R/'art/reverie/tilesheets'/f'{name}.png').convert('RGBA')
assert len(meta['cellules'])==170 and len(bank)==meta['tuiles_uniques']==142
for (x,y),im in bank.items():assert im.getextrema()[3]==(255,255) and im.tobytes()==atlas.crop((x*8,y*8,x*8+8,y*8+8)).tobytes()
d=json.loads(gzip.decompress((R/'payload/WaterfallVillageCapital.rsground.gz').read_bytes()).decode('utf-8-sig'))['Object'];rows={tuple(r['cellule']):r for r in meta['cellules']};assert len(rows)==170;found=set();rive_pixels=0
for i,l in enumerate(d['Layers']):
 for x,col in enumerate(l['Tiles']):
  for y,cell in enumerate(col):
   for sub in cell.get('Layers',[]):
    for f in sub.get('Frames',[]):
     if f['Sheet']!=name:continue
     key=(i,x,y);assert key in rows and key not in found;found.add(key);row=rows[key];assert [f['TexLoc']['X'],f['TexLoc']['Y']]==row['tuile']
     previous=copy.deepcopy(cell);assert previous['Layers'].pop()==sub
     assert hashlib.sha256(json.dumps(previous,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==row['sha256_avant']
     if key in {(0,35,147),(0,35,148)}:
      old=Image.new('RGBA',(8,8))
      for track in previous['Layers']:
       assert len(track['Frames'])==1;frm=track['Frames'][0];loc=frm['TexLoc'];old.alpha_composite(Planches.tuile(frm['Sheet'],loc['X'],loc['Y']))
      new=bank[tuple(row['tuile'])]
      for py in range(8):
       for px in range(8):
        a=old.getpixel((px,py));b=new.getpixel((px,py));r,g,blue,_=a
        if a!=b:
         assert 160<=r<=224 and g>=r and g>=112+blue and blue<130 and b==(248,216,152,255)
         rive_pixels+=1
assert found==set(rows) and rive_pixels==51
# Le nouveau coin sud reproduit bien l'extrait de référence documenté.
region=meta['regions'][-1];assert region['destination_px']==[664,1592,48,32] and region['source_metano_px']==[1108,656,48,32] and region['cellules']==17
refpath=R/region['extrait_verification'];assert hashlib.sha256(refpath.read_bytes()).hexdigest()==region['sha256_extrait'];ref=Image.open(refpath).convert('RGBA')
for key,row in rows.items():
 i,x,y=key
 if i==0 and 83<=x<89 and 199<=y<203:
  assert bank[tuple(row['tuile'])].tobytes()==ref.crop(((x-83)*8,(y-199)*8,(x-82)*8,(y-198)*8)).tobytes()
print('PASS : 170 cases, sept zones, 142 tuiles, pistes sous-jacentes intégralement préservées.')
