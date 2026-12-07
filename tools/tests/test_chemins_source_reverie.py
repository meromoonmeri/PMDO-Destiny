#!/usr/bin/env python3
"""Audit des raccords remplacés par des tuiles natives, sans promesse exhaustive."""
from pathlib import Path
import hashlib,json,struct,sys
from PIL import Image
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tools'));from lib_tiles import read_tilesheet
p=R/'art/source/reverie_raccords_metano';meta=json.loads((p/'manifeste_tuiles.json').read_text(encoding='utf-8'));atlas=Image.open(p/'tuiles_de_metano.png').convert('RGBA');_,bank=read_tilesheet(R/'game/Content/Tile/Reverie_Raccords_Polish.tile')
selected={tuple(e['case']):e for e in meta['cases']};assert len(bank)==494 and len(selected)==210
for pos,row in selected.items():
 im=bank[pos];x,y=pos;source=atlas.crop((8*x,8*y,8*x+8,8*y+8))
 assert source.tobytes()==im.tobytes() and hashlib.sha256(im.tobytes()).hexdigest()==row['sha256_rgba']
 assert im.getextrema()[3]==(255,255) and row['ecart_moyen_initial']<=2.5
h=hashlib.sha256();count=0
for pos in sorted(bank):
 if pos in selected:continue
 h.update(struct.pack('<ii',*pos));h.update(bank[pos].tobytes());count+=1
assert count==meta['autres_cases']==284 and h.hexdigest()==meta['sha256_autres_cases_rgba']
print('PASS : 210 tuiles de source vérifiées, 284 autres tuiles de la banque préservées ; autres raccords non certifiés.')
