"""Exporte le DTEF approuve vers les formats .tile/AutoTile PMDO, hors moteur.
Reproduction de l'agencement documente dans DtefImportHelper/ImportHelper.
"""
from pathlib import Path
import io,struct,json,re
from PIL import Image
import numpy as np
M=[0x89,0x9B,0x13,0x09,0x0A,0x03,0xCD,0xFF,0x37,0x05,0x00,0x06,0x4C,0x6E,0x26,0x0C,0x01,-1,0x3F,0xCF,0x0B,0x08,0x0F,0x02,0x9F,0x6F,0x0E,0x0D,0x04,0x07,0x7F,0xEF,0x4D,0x27,0x1B,0x8B,0xBF,0xDF,0x8D,0x17,0x2E,0x4E,0x8F,0x1F,0x4F,0x2F,0x5F,0xAF]
BANK='BoisPerdusFleursNocturnes'
def export(src,out,templates):
 src=Path(src);out=Path(out);positions={};blobs=[];dedup={};variants=[]
 for vi in range(3):
  image=Image.open(src/f'tileset_{vi}.png').convert('RGBA');anim=[]
  for p in src.glob(f'tileset_{vi}_frame*.png'):
   m=re.fullmatch(r'tileset_\d_frame(\d+)_(\d+)\.(\d+)\.png',p.name)
   if m:anim.append((*map(int,m.groups()),p))
  anim.sort(key=lambda x:x[:2]);sheets=[image]+[Image.open(x[3]).convert('RGBA') for x in anim]
  variants.append((sheets,anim))
  for si,sheet in enumerate(sheets):
   assert sheet.size==(432,192)
   for y in range(8):
    for x in range(18):
     tile=sheet.crop((x*24,y*24,(x+1)*24,(y+1)*24))
     if not tile.getchannel('A').getbbox():continue
     a=np.array(tile,dtype=np.uint16);a[:,:,:3]=(a[:,:,:3]*a[:,:,3:4]+127)//255
     b=io.BytesIO();Image.fromarray(a.astype('uint8')).save(b,format='PNG');png=b.getvalue();blob=struct.pack('<q',len(png))+png
     if blob not in dedup:dedup[blob]=len(blobs);blobs.append(blob)
     positions[(x+vi*18,y+si*8)]=dedup[blob]
 headerlen=8+16*len(positions);offsets=[];offset=headerlen
 for b in blobs:offsets.append(offset);offset+=len(b)
 head=struct.pack('<ii',24,len(positions))+b''.join(struct.pack('<iiq',x,y,offsets[n]) for (x,y),n in positions.items())
 bank=out/f'game/Content/Tile/{BANK}.tile';bank.parent.mkdir(parents=True,exist_ok=True);bank.write_bytes(head+b''.join(blobs))
 counts={}
 for part,kind in enumerate(['wall','secondary','floor']):
  doc=json.loads((Path(templates)/f'lost_wood_{kind}.json').read_text(encoding='utf-8-sig'))
  doc['Object']['Name']={'DefaultText':f'Bois Perdus — Fleurs nocturnes ({kind})','LocalTexts':{'fr':f'Bois Perdus — Fleurs nocturnes ({kind})'}}
  doc['Object']['Comment']='Variante approuvee par Kaori ; derivee de MystifyingForest / PMDCollab RawAsset. Palette et corolles adaptees par code ; credits conserves dans art/source/bois_perdus_fleurs_nocturnes/PROVENANCE_ET_CONTROLES.json.'
  tiles={'$type':'RogueEssence.Dungeon.AutoTileAdjacent, RogueEssence'};n=0
  for j,code in enumerate(M):
   if code<0:continue
   row=[];x=part*6+j%6;y=j//6
   for vi,(sheets,anim) in enumerate(variants):
    if (x+vi*18,y) not in positions:continue
    layers=[{'Frames':[{'Sheet':BANK,'TexLoc':{'X':x+vi*18,'Y':y}}],'FrameLength':999}]
    for layer in sorted(set(a[0] for a in anim)):
     phases=[];duration=None
     for index_animation,(li,fi,du,p) in enumerate(anim):
      if li!=layer:continue
      duration=du
      if (x+vi*18,y+(index_animation+1)*8) in positions:phases.append({'Sheet':BANK,'TexLoc':{'X':x+vi*18,'Y':y+(index_animation+1)*8}})
     if phases:layers.append({'Frames':phases,'FrameLength':duration})
    row.append(layers);n+=1
   assert row,(kind,code)
   tiles[f'Tilex{code:02X}']=row
  doc['Object']['Tiles']=tiles;p=out/f'game/Data/AutoTile/lost_wood_{kind}.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n');counts[kind]=n
 return {'bank':BANK,'tile_positions':len(positions),'unique_png_blobs':len(blobs),'variants_by_kind':counts,'engine_import':False}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--sortie',type=Path,required=True);p.add_argument('--modeles',type=Path,required=True);a=p.parse_args();print(json.dumps(export(a.source,a.sortie,a.modeles),indent=2))
