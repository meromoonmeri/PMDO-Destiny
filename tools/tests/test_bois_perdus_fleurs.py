"""Tests du lot floral historique conserve : donnees et PNG natifs, pas execution graphique PMDO."""
from pathlib import Path
import json,re,sys,struct,io
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
BANK='BoisPerdusFleursNocturnes'
M=[0x89,0x9B,0x13,0x09,0x0A,0x03,0xCD,0xFF,0x37,0x05,0x00,0x06,0x4C,0x6E,0x26,0x0C,0x01,-1,0x3F,0xCF,0x0B,0x08,0x0F,0x02,0x9F,0x6F,0x0E,0x0D,0x04,0x07,0x7F,0xEF,0x4D,0x27,0x1B,0x8B,0xBF,0xDF,0x8D,0x17,0x2E,0x4E,0x8F,0x1F,0x4F,0x2F,0x5F,0xAF]
def main():
 src=ROOT/'art/dtef'/BANK;raw=(ROOT/'game/Content/Tile'/f'{BANK}.tile').read_bytes();ts,count=struct.unpack_from('<ii',raw);assert ts==24 and count==1641
 positions={};cache={}
 for i in range(count):
  x,y,pos=struct.unpack_from('<iiq',raw,8+16*i);assert (x,y) not in positions and pos>=8+16*count
  size=struct.unpack_from('<q',raw,pos)[0];assert size>0 and pos+8+size<=len(raw)
  if pos not in cache:cache[pos]=np.array(Image.open(io.BytesIO(raw[pos+8:pos+8+size])).convert('RGBA'))
  assert cache[pos].shape==(24,24,4);positions[x,y]=cache[pos]
 comparisons=0
 for vi in range(3):
  paths=[src/f'tileset_{vi}.png']
  specs=[]
  for f in src.glob(f'tileset_{vi}_frame*.png'):
   m=re.fullmatch(r'tileset_\d_frame(\d+)_(\d+)\.(\d+)\.png',f.name);assert m;specs.append((*map(int,m.groups()),f))
  specs.sort(key=lambda v:v[:2]);paths += [s[3] for s in specs]
  for si,p in enumerate(paths):
   im=np.array(Image.open(p).convert('RGBA'),dtype=np.uint16);assert im.shape==(192,432,4)
   for y in range(8):
    for x in range(18):
     tile=im[y*24:(y+1)*24,x*24:(x+1)*24].copy();loc=(x+vi*18,y+si*8)
     if not tile[:,:,3].any():assert loc not in positions;continue
     tile[:,:,:3]=(tile[:,:,:3]*tile[:,:,3:4]+127)//255
     assert np.array_equal(tile.astype('uint8'),positions[loc]),(p.name,x,y)
     comparisons+=1
 assert comparisons==count
 for part,kind in enumerate(('wall','secondary','floor')):
  tiles=json.loads((ROOT/f'art/source/bois_perdus_sous_bois/avant/AutoTile/lost_wood_{kind}.json').read_text())['Object']['Tiles'];assert len(tiles)==48
  for j,code in enumerate(M):
   if code<0:continue
   row=tiles[f'Tilex{code:02X}'];assert row
   for variant in row:
    assert variant[0]['FrameLength']==999 and len(variant[0]['Frames'])==1
    for layer in variant:
     for f in layer['Frames']:assert f['Sheet']==BANK and (f['TexLoc']['X'],f['TexLoc']['Y']) in positions
    if len(variant)>1:
     expected=[(25,16)] if kind=='secondary' and code==0xFF else [(25,16),(15,16)]
     assert [(v['FrameLength'],len(v['Frames'])) for v in variant[1:]]==expected
     # La couche de scintillement FF est entierement transparente dans le DTEF source.
 zone=json.loads((ROOT/'game/Data/Zone/lost_wood.json').read_text())['Object'];assert len(zone['Segments'])==2
 for seg in zone['Segments']:
  assert len(seg['Floors'])==4
  for floor in seg['Floors']:
   steps=floor['GenSteps'];text=json.dumps(steps);assert 'destiny_lost_wood_ruine_' not in text
   assert sum(v['Value'].get('Script')=='DestinyLostWoodRiviereEtLucioles' for v in steps)==1
   # Les plans procéduraux ont été diversifiés en 0.8.4 ; il reste un seul générateur de grille par étage.
   paths=[v['Value'].get('$type','') for v in steps if '.GridPath' in v['Value'].get('$type','')]
   assert len(paths)==1 and any(t in paths[0] for t in ('GridPathBranch', 'GridPathCircle', 'GridPathGrid'))
   assert 'Tiny Woods.ogg' in text and 'DestinyLostWoodLesson' in text
 s=(ROOT/'game/Data/Script/destiny/mapgen_lost_wood.lua').read_text()
 assert 'LostWoodPierresV3' not in s and 'coucheGalets' not in s
 assert "AnimLayer('Lucioles')" in s and "ObjAnimData('LostWoodLucioles'" in s and "AutoTile('lost_wood_sentiers')" in s
 print(f'PASS : {count} cellules natives comparees pixel a pixel, 47 raccords x3 matieres, phases 25/15 ticks, 8 etages sans ruines, lucioles et lecons referencees. Pas un test moteur.')
if __name__=='__main__':main()
